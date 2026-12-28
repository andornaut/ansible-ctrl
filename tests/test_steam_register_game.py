import importlib.util
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "roles/games/files/steam-register-game.py"

APP_ID = 3000000000
LAYOUT = "layout.vdf"


def load(path):
    """Import a script whose file name is not a module name, writing no bytecode beside it."""
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    written, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = written
    return module


register = load(SCRIPT)

OTHER = (
    b"\0shortcuts\0\x000\0\x02appid\0\x01\0\0\x80\x01appname\0Other\0\x07big\0\x01\0\0\0\0\0\0\xff"
    b"\0tags\0\x010\0Favourite\0\x08\x08\x08\x08"
)


class RegisterTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.steam = Path(directory.name)
        self.shortcuts = self.steam / "userdata/123/config/shortcuts.vdf"
        self.shortcuts.parent.mkdir(parents=True)
        self.configset = self.steam / "steamapps/common/Steam Controller Configs/123/config/configset_S1.vdf"
        self.running = False

    def run_script(self, **overrides):
        config = {
            "steam_dir": str(self.steam),
            "app_id": APP_ID,
            "shortcut": {"AppName": "World of Warcraft", "Exe": '"/games/a b.exe"'},
            "controller": {"serial": "S1", "template": LAYOUT},
            **overrides,
        }
        out = StringIO()
        with (
            mock.patch.dict(os.environ, {"STEAM_REGISTER_CONFIG": json.dumps(config)}),
            mock.patch.object(register, "steam_running", lambda: self.running),
            redirect_stdout(out),
            redirect_stderr(StringIO()),
        ):
            register.main()
        return out.getvalue().splitlines()

    def entries(self):
        return register.read_binary(self.shortcuts.read_bytes())["shortcuts"]

    def layouts(self):
        return register.read_text(self.configset.read_text())["controller_config"]

    def write_layouts(self, layouts):
        self.configset.parent.mkdir(parents=True, exist_ok=True)
        self.configset.write_text(register.write_text({"controller_config": layouts}))

    def test_registers_a_new_game_and_then_changes_nothing(self):
        self.assertEqual(self.run_script(), [str(self.shortcuts), str(self.configset)])
        entry = self.entries()["0"]
        self.assertEqual((entry["appid"], entry["Exe"]), (APP_ID, '"/games/a b.exe"'))
        chosen = {"template": LAYOUT}
        self.assertEqual(self.layouts(), {"world of warcraft": chosen, str(APP_ID): chosen})
        self.assertEqual(self.run_script(), [])

    def test_keeps_other_games_and_the_fields_steam_owns(self):
        self.shortcuts.write_bytes(OTHER)
        self.run_script()
        before = register.read_binary(OTHER)["shortcuts"]["0"]
        self.assertEqual(self.entries()["0"], before)
        values = {"shortcuts": self.entries()}
        values["shortcuts"]["1"]["LastPlayTime"] = 99
        self.shortcuts.write_bytes(register.write_binary(values))
        self.run_script(shortcut={"AppName": "World of Warcraft", "exe": "new"})
        self.assertEqual(len(self.entries()), 2)
        entry = self.entries()["1"]
        self.assertEqual((entry["LastPlayTime"], entry["Exe"]), (99, "new"))
        self.assertNotIn("exe", entry)

    def test_keeps_a_layout_picked_in_steam(self):
        for picked in ({"world of warcraft": {"workshop": "1"}}, {"413080": {"template": "mine.vdf"}}):
            with self.subTest(picked=picked):
                self.write_layouts(picked)
                self.run_script()
                self.assertEqual({k: v for k, v in self.layouts().items() if k in picked}, picked)

    def test_adds_no_second_key_beside_a_picked_layout(self):
        self.write_layouts({str(APP_ID): {"workshop": "1"}})
        self.run_script()
        self.assertEqual(list(self.layouts()), [str(APP_ID)])

    def test_returns_the_desktop_layout_to_the_default(self):
        self.write_layouts({"413080": {"template": LAYOUT}, "620": {"template": LAYOUT}})
        self.run_script()
        self.assertNotIn("413080", self.layouts())
        self.assertIn("620", self.layouts())

    def test_returns_a_desktop_layout_with_a_retired_template_to_the_default(self):
        self.write_layouts({"413080": {"template": "old.vdf"}})
        controller = {"serial": "S1", "template": LAYOUT, "retired": ["old.vdf"]}
        self.run_script(controller=controller)
        self.assertNotIn("413080", self.layouts())

    def test_writes_no_layout_without_a_controller(self):
        self.assertEqual(self.run_script(controller=None), [str(self.shortcuts)])

    def test_changes_nothing_while_steam_runs(self):
        self.running = True
        with self.assertRaises(SystemExit) as raised:
            self.run_script()
        self.assertEqual(raised.exception.code, register.STEAM_RUNNING)
        self.assertFalse(self.shortcuts.exists())

    def test_accepts_a_running_steam_with_nothing_to_change(self):
        self.run_script()
        self.running = True
        self.assertEqual(self.run_script(), [])

    def test_check_reports_without_writing_even_while_steam_runs(self):
        self.running = True
        self.assertEqual(self.run_script(check=True), [str(self.shortcuts), str(self.configset)])
        self.assertFalse(self.shortcuts.exists())

    def test_refuses_a_file_it_cannot_reproduce_and_leaves_the_others(self):
        self.configset.parent.mkdir(parents=True)
        for content in ('"controller_config" { }\n', '"controller_config"\n{\n', "// note\n"):
            with self.subTest(content=content):
                self.configset.write_text(content)
                with self.assertRaises(SystemExit):
                    self.run_script()
                self.assertEqual(self.configset.read_text(), content)
                self.assertFalse(self.shortcuts.exists())
        self.shortcuts.write_bytes(OTHER[:-3])
        with self.assertRaises(SystemExit):
            self.run_script(controller=None)

    def test_requires_a_signed_in_account(self):
        (self.steam / "userdata/0/config").mkdir(parents=True)
        self.shortcuts.parent.rmdir()
        self.shortcuts.parent.parent.rmdir()
        with self.assertRaises(SystemExit):
            self.run_script()

    def test_finds_steam_by_process_name(self):
        proc = self.steam / "proc"
        (proc / "12").mkdir(parents=True)
        (proc / "12/comm").write_text("steamwebhelper\n")
        self.assertFalse(register.steam_running(proc))
        (proc / "12/comm").write_text("steam\n")
        self.assertTrue(register.steam_running(proc))


if __name__ == "__main__":
    unittest.main()
