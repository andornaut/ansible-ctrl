import importlib.util
import io
import json
import os
import stat
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "roles/dev/files/configure-agent-tools.py"
spec = importlib.util.spec_from_file_location("agent_tools", SCRIPT)
mcp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mcp)
HAS_TOMLKIT = importlib.util.find_spec("tomlkit") is not None
HARNESSES = sorted(mcp.FILES) if HAS_TOMLKIT else ["antigravity", "claude", "pi", "pi-roam"]
SERVERS = {
    "browser": {"command": "/usr/bin/docker", "args": ["run", "image:1"], "timeout": "600"},
    "home": {"url": "http://home.internal/mcp"},
}


def read(home, harness):
    text = (home / mcp.FILES[harness]).read_text()
    if harness == "codex":
        return tomllib.loads(text)["mcp_servers"]
    if harness == "vibe":
        return {record.pop("name"): record for record in tomllib.loads(text)["mcp_servers"]}
    return json.loads(text)["mcpServers"]


class AgentToolsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)

    def write(self, harness, text):
        path = self.home / mcp.FILES[harness]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_every_tool_gets_the_same_servers_and_a_second_run_changes_nothing(self):
        self.assertEqual(mcp.configure(self.home, HARNESSES, SERVERS), [*HARNESSES, "shared"])
        for harness in HARNESSES:
            with self.subTest(harness=harness):
                records = read(self.home, harness)
                self.assertEqual(set(records), set(SERVERS))
                self.assertEqual(records["browser"]["command"], "/usr/bin/docker")
                self.assertEqual(records["browser"]["args"], ["run", "image:1"])
                self.assertEqual(records["home"]["url"], "http://home.internal/mcp")
        self.assertEqual(mcp.configure(self.home, HARNESSES, SERVERS), [])

    def test_only_fields_a_tool_accepts_are_written(self):
        mcp.configure(self.home, HARNESSES, SERVERS)
        self.assertEqual(set(read(self.home, "pi-roam")["browser"]), {"command", "args"})
        self.assertEqual(set(read(self.home, "antigravity")["browser"]), {"command", "args"})
        self.assertEqual(set(read(self.home, "antigravity")["home"]), {"url"})
        self.assertEqual(read(self.home, "pi")["browser"]["timeout"], 600)
        self.assertEqual(read(self.home, "claude")["home"]["type"], "http")
        if HAS_TOMLKIT:
            self.assertEqual(read(self.home, "codex")["browser"]["tool_timeout_sec"], 600)
            self.assertEqual(read(self.home, "vibe")["home"]["transport"], "streamable-http")

    def test_a_server_dropped_from_the_list_is_removed_and_an_unlisted_one_stays(self):
        mcp.configure(self.home, HARNESSES, SERVERS)
        for harness in HARNESSES:
            path = self.home / mcp.FILES[harness]
            if harness == "codex":
                path.write_text(path.read_text() + '\n[mcp_servers.own]\ncommand = "own"\n')
            elif harness == "vibe":
                path.write_text(
                    path.read_text() + '\n[[mcp_servers]]\nname = "own"\ntransport = "stdio"\ncommand = "own"\n'
                )
            else:
                document = json.loads(path.read_text())
                document["mcpServers"]["own"] = {"command": "own"}
                path.write_text(json.dumps(document))
        mcp.configure(self.home, HARNESSES, {"home": SERVERS["home"]})
        for harness in HARNESSES:
            with self.subTest(harness=harness):
                self.assertEqual(set(read(self.home, harness)), {"home", "own"})

    def test_a_removal_is_retried_after_a_failed_run(self):
        mcp.configure(self.home, ["claude", "pi"], SERVERS)
        path = self.home / mcp.FILES["pi"]
        good = path.read_text()
        path.write_text("not json")
        with self.assertRaises(ValueError):
            mcp.configure(self.home, ["claude", "pi"], {})
        path.write_text(good)
        mcp.configure(self.home, ["claude", "pi"], {})
        self.assertEqual(read(self.home, "pi"), {})

    def test_json_update_keeps_other_settings_and_extra_server_fields(self):
        original = {
            "unrelated": {"enabled": True},
            "mcpServers": {"browser": {"command": "old", "url": "http://old", "env": {"FIXTURE": "reference"}}},
        }
        self.write("claude", json.dumps(original))
        mcp.configure(self.home, ["claude"], SERVERS)
        document = json.loads((self.home / ".claude.json").read_text())
        self.assertEqual(document["unrelated"], {"enabled": True})
        self.assertEqual(
            document["mcpServers"]["browser"],
            {
                "type": "stdio",
                "command": "/usr/bin/docker",
                "args": ["run", "image:1"],
                "env": {"FIXTURE": "reference"},
            },
        )

    @unittest.skipUnless(HAS_TOMLKIT, "needs tomlkit")
    def test_codex_update_keeps_comments_and_other_tables(self):
        before = '# comment\nmodel = "fixture-model"\n\n[mcp_servers.own]\ncommand = "own"\n'
        after = '\n[mcp_servers.browser.env]\nFIXTURE = "reference"\n\n[projects."/srv/a"]\ntrust_level = "trusted"\n'
        self.write("codex", before + '\n[mcp_servers."browser"]\ncommand = "old"\nenabled = true\n' + after)
        mcp.configure(self.home, ["codex"], SERVERS)
        text = (self.home / mcp.FILES["codex"]).read_text()
        self.assertTrue(text.startswith(before))
        document = tomllib.loads(text)
        self.assertEqual(document["projects"], {"/srv/a": {"trust_level": "trusted"}})
        browser = document["mcp_servers"]["browser"]
        self.assertEqual(browser["env"], {"FIXTURE": "reference"})
        self.assertTrue(browser["enabled"])
        self.assertEqual(browser["args"], ["run", "image:1"])
        self.assertEqual(set(document["mcp_servers"]), {"own", "browser", "home"})

    @unittest.skipUnless(HAS_TOMLKIT, "needs tomlkit")
    def test_vibe_update_accepts_an_empty_inline_list_before_other_tables(self):
        self.write("vibe", 'theme = "fixture"\nmcp_servers = []\n\n[tools]\nbash = true\n')
        mcp.configure(self.home, ["vibe"], SERVERS)
        document = tomllib.loads((self.home / mcp.FILES["vibe"]).read_text())
        self.assertEqual((document["theme"], document["tools"]), ("fixture", {"bash": True}))
        self.assertEqual([record["name"] for record in document["mcp_servers"]], ["browser", "home"])

    def test_an_empty_file_is_filled(self):
        self.write("antigravity", "")
        mcp.configure(self.home, ["antigravity"], SERVERS)
        self.assertEqual(set(read(self.home, "antigravity")), set(SERVERS))

    def test_projects_in_lists_only_directories_directly_inside(self):
        (self.home / "src/one/nested").mkdir(parents=True)
        (self.home / "src/file").write_text("")
        self.assertEqual(mcp.projects_in([self.home / "src"]), [str(self.home / "src/one")])

    def test_claude_trusts_new_and_unaccepted_projects_and_keeps_their_other_fields(self):
        path = self.write("claude", json.dumps({"projects": {"/p/a": {"hasTrustDialogAccepted": False, "own": 1}}}))
        self.assertEqual(mcp.configure(self.home, ["claude"], {}, ["/p/a", "/p/b"]), ["claude", "shared"])
        self.assertEqual(
            json.loads(path.read_text())["projects"],
            {"/p/a": {"hasTrustDialogAccepted": True, "own": 1}, "/p/b": {"hasTrustDialogAccepted": True}},
        )
        self.assertEqual(mcp.configure(self.home, ["claude"], {}, ["/p/a", "/p/b"]), [])

    @unittest.skipUnless(HAS_TOMLKIT, "needs tomlkit")
    def test_codex_trusts_new_projects_and_keeps_an_untrusted_one(self):
        path = self.write(
            "codex",
            '[projects."/p/a"]\ntrust_level = "untrusted"\n\n[tui]\nx = 1\n\n'
            '[projects."/p/b"]\ntrust_level = "trusted"\n',
        )
        projects = ["/p/a", "/p/b", "/p/c.com"]
        mcp.configure(self.home, ["codex"], SERVERS, projects)
        document = tomllib.loads(path.read_text())
        levels = {project: record["trust_level"] for project, record in document["projects"].items()}
        self.assertEqual(levels, {"/p/a": "untrusted", "/p/b": "trusted", "/p/c.com": "trusted"})
        self.assertEqual(document["tui"], {"x": 1})
        self.assertEqual(mcp.configure(self.home, ["codex"], SERVERS, projects), [])

    def test_atomic_update_preserves_symlink_and_mode(self):
        target = self.home / "managed.json"
        target.write_text("{}\n")
        target.chmod(0o640)
        (self.home / ".claude.json").symlink_to(target)
        mcp.configure(self.home, ["claude"], SERVERS)
        self.assertTrue((self.home / ".claude.json").is_symlink())
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o640)

    def test_check_mode_reports_changes_and_writes_nothing(self):
        self.assertEqual(mcp.configure(self.home, ["pi"], SERVERS, check=True), ["pi", "shared"])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_a_concurrent_change_is_not_overwritten(self):
        for mutation in ["rewrite", "replace", "symlink"]:
            with self.subTest(mutation=mutation):
                config = self.home / f"{mutation}.json"
                config.write_text("{}\n")

                def change(mutation=mutation, config=config):
                    other = self.home / f"{mutation}-other"
                    other.write_text("{}\n")
                    if mutation == "rewrite":
                        config.write_text('{"concurrent": true}\n')
                    elif mutation == "replace":
                        other.replace(config)
                    else:
                        config.unlink()
                        config.symlink_to(other)

                with self.assertRaisesRegex(ValueError, "concurrently"):
                    mcp.write(config, lambda original: "changed\n", before_write=change)
                self.assertNotEqual(config.read_text(), "changed\n")

    def test_a_read_that_updates_the_access_time_is_not_a_concurrent_change(self):
        config = self.write("claude", "{}\n")
        modified = config.stat().st_mtime_ns

        def read_later():
            os.utime(config, ns=(modified + 5_000_000_000, modified))

        self.assertTrue(mcp.write(config, lambda _: "changed\n", before_write=read_later))

    @unittest.skipUnless(HAS_TOMLKIT, "needs tomlkit")
    def test_a_failure_withholds_file_contents(self):
        self.write("claude", "fixture-invalid-document")
        arguments = [str(SCRIPT), "--home", str(self.home), "--harness", "claude", "--servers", "{}"]
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", arguments),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
            self.assertRaises(SystemExit) as result,
        ):
            mcp.main()
        self.assertEqual(result.exception.code, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertNotIn("fixture-invalid-document", stderr.getvalue())
        self.assertIn("contents are withheld", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
