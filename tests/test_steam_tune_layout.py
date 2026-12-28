import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "roles/games/files/steam-tune-layout.py"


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


tune = load(SCRIPT)


def button(name, *settings):
    press = [["bindings", [["binding", f"key_press {name}"]]]]
    if settings:
        press.append(["settings", [list(pair) for pair in settings]])
    return [name, [["activators", [["Full_Press", press]]]]]


def group(group_id, mode, *inputs):
    return ["group", [["id", group_id], ["mode", mode], ["inputs", list(inputs)]]]


class TuneTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "layout.vdf"
        self.write(
            group("0", "dpad", button("click", ("haptic_intensity", "2"))),
            group("1", "absolute_mouse", button("click"), button("touch", ("long_press_time", "200"))),
        )

    def write(self, *groups):
        sources = [["0", "dpad active"], ["1", "right_trackpad active"]]
        preset = ["preset", [["id", "0"], ["group_source_bindings", sources]]]
        self.path.write_text(tune.write([["controller_mappings", [*groups, preset]]]))

    def run_script(self, **config):
        with mock.patch.dict(os.environ, {"STEAM_TUNE_CONFIG": json.dumps({"path": str(self.path), **config})}):
            tune.main()

    def group(self, index):
        root = tune.child(tune.read(self.path.read_text()), "controller_mappings")
        return tune.values(root, "group")[index]

    def settings(self, index, name):
        """The settings of the one activator of an input."""
        activator = tune.activators(tune.child(tune.child(self.group(index), "inputs"), name))[0]
        return dict(tune.child(activator, "settings"))

    def test_sets_every_activator_and_keeps_its_other_settings(self):
        self.run_script(activators={"haptic_intensity": "0"})
        self.assertEqual(self.settings(0, "click"), {"haptic_intensity": "0"})
        self.assertEqual(self.settings(1, "click"), {"haptic_intensity": "0"})
        self.assertEqual(self.settings(1, "touch"), {"long_press_time": "200", "haptic_intensity": "0"})

    def test_pad_clicks_win_over_activators_and_reach_only_pads(self):
        self.run_script(activators={"haptic_intensity": "0"}, pad_clicks={"haptic_intensity": "1"})
        self.assertEqual(self.settings(0, "click"), {"haptic_intensity": "0"})
        self.assertEqual(self.settings(1, "click"), {"haptic_intensity": "1"})
        self.assertEqual(self.settings(1, "touch")["haptic_intensity"], "0")

    def test_a_click_with_a_start_press_gets_pad_clicks_there_only(self):
        presses = [[name, [["bindings", []]]] for name in ("Start_Press", "Full_Press", "Double_Press")]
        self.write(group("1", "absolute_mouse", ["click", [["activators", presses]]]))
        self.run_script(activators={"haptic_intensity": "0"}, pad_clicks={"haptic_intensity": "1"})
        click = tune.child(tune.child(self.group(0), "inputs"), "click")
        found = {
            name: dict(tune.child(press, "settings"))["haptic_intensity"]
            for name, press in tune.child(click, "activators")
        }
        self.assertEqual(found, {"Start_Press": "1", "Full_Press": "0", "Double_Press": "0"})

    def test_sets_the_groups_of_a_mode(self):
        self.run_script(modes={"absolute_mouse": {"trackball": "0"}})
        self.assertEqual(dict(tune.child(self.group(1), "settings")), {"trackball": "0"})
        self.assertEqual(tune.child(self.group(0), "settings"), [])

    def test_a_second_run_changes_nothing(self):
        config = {"activators": {"haptic_intensity": "0"}, "modes": {"dpad": {"deadzone": "1"}}}
        self.run_script(**config)
        first = self.path.read_text()
        self.run_script(**config)
        self.assertEqual(self.path.read_text(), first)

    def refuses(self, **config):
        before = self.path.read_text()
        with self.assertRaises(SystemExit) as raised:
            self.run_script(**config)
        self.assertNotIn(raised.exception.code, (None, 0))
        self.assertEqual(self.path.read_text(), before)

    def test_refuses_a_mode_the_layout_does_not_have(self):
        self.refuses(modes={"scrollwheel": {"scroll_friction": "0"}})

    def test_refuses_a_pad_without_a_click(self):
        self.write(group("1", "absolute_mouse", button("touch")))
        self.refuses(pad_clicks={"haptic_intensity": "1"})

    def test_refuses_a_file_it_cannot_reproduce(self):
        self.path.write_text(self.path.read_text() + "// a comment\n")
        with self.assertRaises((SystemExit, ValueError)):
            self.run_script()


if __name__ == "__main__":
    unittest.main()
