#!/usr/bin/python3
"""Give every agent tool the same MCP servers, and trust projects in those that ask per project.

~/.agents/mcp.json holds exactly the given servers, so it also records which ones the last run
managed. In each tool's own file only those servers are added, updated or removed: other servers,
other settings and extra fields on a managed server stay.

Codex and Claude Code record trust per project, so each directory in the given parents gets an
entry. Codex can also record a project as untrusted, which stays.
"""

import argparse
import fcntl
import json
import os
import stat
import tempfile
from pathlib import Path

try:
    import tomlkit
    from tomlkit.items import AoT
except ModuleNotFoundError:
    # A dry run on a fresh host, which has not installed python3-tomlkit.
    tomlkit = None

SHARED = ".agents/mcp.json"
FILES = {
    "antigravity": ".gemini/config/mcp_config.json",
    "claude": ".claude.json",
    "codex": ".codex/config.toml",
    "pi": ".pi/agent/mcp.json",
    "pi-roam": ".config/pi/server/default/mcp.json",
    "vibe": ".vibe/config.toml",
}
CONNECTION = ("type", "transport", "command", "args", "url")
# Seconds a tool call may take. Antigravity, Claude Code and Pi Roam have no such setting to write.
TIMEOUT = {"codex": "tool_timeout_sec", "pi": "timeout", "vibe": "tool_timeout_sec"}


def connection(harness, server):
    """The fields that say how a tool reaches a server, in that tool's own format."""
    stdio = "command" in server
    fields = {"command": server["command"], "args": server["args"]} if stdio else {"url": server["url"]}
    if harness in ("claude", "shared"):
        return {"type": "stdio" if stdio else "http", **fields}
    if harness == "vibe":
        fields = {"transport": "stdio" if stdio else "streamable-http", **fields}
    if harness in TIMEOUT and "timeout" in server:
        fields[TIMEOUT[harness]] = int(server["timeout"])
    return fields


def update(record, wanted):
    for key in CONNECTION:
        if key in record and key not in wanted:
            del record[key]
    for key, value in wanted.items():
        if key not in record or record[key] != value:
            record[key] = value


def merge(records, harness, servers, removed, new=dict):
    for name in removed:
        if name in records:
            del records[name]
    for name, server in servers.items():
        if name not in records:
            records[name] = new()
        update(records[name], connection(harness, server))


def render_json(harness, original, servers, removed):
    document = json.loads(original) if original.strip() else {}
    before = json.dumps(document)
    merge(document.setdefault("mcpServers", {}), harness, servers, removed)
    return original if json.dumps(document) == before else json.dumps(document, ensure_ascii=False, indent=2) + "\n"


def render_codex(original, servers, removed):
    document = tomlkit.parse(original)
    if "mcp_servers" not in document:
        document["mcp_servers"] = tomlkit.table(is_super_table=True)
    merge(document["mcp_servers"], "codex", servers, removed, tomlkit.table)
    return tomlkit.dumps(document)


def render_vibe(original, servers, removed):
    document = tomlkit.parse(original)
    records = document.get("mcp_servers")
    if not isinstance(records, AoT):
        existing = records.unwrap() if records is not None else []
        if records is not None:
            document.remove("mcp_servers")
        document["mcp_servers"] = tomlkit.aot()
        records = document["mcp_servers"]
        for record in existing:
            table = tomlkit.table()
            table.update(record)
            records.append(table)
    for index in reversed(range(len(records))):
        if records[index].get("name") in removed:
            del records[index]
    for name, server in servers.items():
        record = next((record for record in records if record.get("name") == name), None)
        if record is None:
            table = tomlkit.table()
            table["name"] = name
            update(table, connection("vibe", server))
            records.append(table)
        else:
            update(record, connection("vibe", server))
    return tomlkit.dumps(document)


def trust_claude(original, projects):
    document = json.loads(original)
    records = document.setdefault("projects", {})
    missing = [project for project in projects if not records.get(project, {}).get("hasTrustDialogAccepted")]
    for project in missing:
        records.setdefault(project, {})["hasTrustDialogAccepted"] = True
    return json.dumps(document, ensure_ascii=False, indent=2) + "\n" if missing else original


def trust_codex(original, projects):
    document = tomlkit.parse(original)
    if "projects" not in document:
        document["projects"] = tomlkit.table(is_super_table=True)
    records = document["projects"]
    for project in projects:
        if project not in records:
            records[project] = tomlkit.table()
        if "trust_level" not in records[project]:
            records[project]["trust_level"] = "trusted"
    return tomlkit.dumps(document)


TRUST = {"claude": trust_claude, "codex": trust_codex}


def projects_in(parents):
    return sorted(str(path) for parent in parents for path in parent.iterdir() if path.is_dir())


def render(harness, original, servers, removed):
    if harness == "codex":
        return render_codex(original, servers, removed)
    if harness == "vibe":
        return render_vibe(original, servers, removed)
    return render_json(harness, original, servers, removed)


def shared_document(servers):
    document = {"mcpServers": {name: connection("shared", server) for name, server in servers.items()}}
    return json.dumps(document, ensure_ascii=False, indent=2) + "\n"


def identity(path):
    """What changes when something else writes the file. Not the access time, which reading sets."""
    if not path.exists():
        return None
    status = path.stat()
    return status.st_dev, status.st_ino, status.st_mtime_ns, status.st_size, status.st_mode, status.st_uid


def write(source, rendering, check=False, before_write=lambda: None):
    """Replace a file atomically, unless something else changed it since it was read."""
    path = source.resolve()
    if not check:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = temporary = None
    try:
        if not check:
            lock = os.open(path.parent, os.O_RDONLY)
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        before = identity(path)
        metadata = path.stat() if before else None
        original = path.read_text() if metadata else ""
        if metadata and metadata.st_uid != os.getuid():
            raise ValueError("Configuration belongs to another account")
        rendered = rendering(original)
        if rendered == original:
            return False
        if check:
            return True
        fd, temporary = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
        with os.fdopen(fd, "w") as stream:
            if metadata:
                os.fchown(stream.fileno(), metadata.st_uid, metadata.st_gid)
            os.fchmod(stream.fileno(), stat.S_IMODE(metadata.st_mode) if metadata else 0o600)
            stream.write(rendered)
            stream.flush()
            os.fsync(stream.fileno())
        before_write()
        if (
            source.resolve() != path
            or identity(path) != before
            or (path.read_text() if path.exists() else "") != original
        ):
            raise ValueError("Configuration changed concurrently; retry")
        Path(temporary).replace(path)
        temporary = None
        return True
    finally:
        if temporary:
            Path(temporary).unlink()
        if lock is not None:
            os.close(lock)


def configure(home, harnesses, servers, projects=(), check=False):
    def rendering(harness, original):
        text = render(harness, original, servers, removed)
        return TRUST[harness](text, projects) if projects and harness in TRUST else text

    shared = home / SHARED
    managed = json.loads(shared.read_text())["mcpServers"] if shared.exists() else {}
    removed = [name for name in managed if name not in servers]
    changed = [
        harness
        for harness in harnesses
        if write(
            home / FILES[harness],
            lambda original, harness=harness: rendering(harness, original),
            check,
        )
    ]
    # Last: until every tool has dropped a removed server, this file still names it.
    if write(shared, lambda _: shared_document(servers), check):
        changed.append("shared")
    return changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--harness", choices=sorted(FILES), action="append", required=True)
    parser.add_argument(
        "--servers", type=json.loads, required=True, help="JSON object: name to command and args, or url"
    )
    parser.add_argument("--trust-projects-in", type=Path, action="append", default=[], metavar="PARENT")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if tomlkit is None:
        if not args.check:
            parser.exit(1, "python3-tomlkit is not installed\n")
        print(json.dumps({"changed": args.harness}))
        return
    try:
        changed = configure(args.home, args.harness, args.servers, projects_in(args.trust_projects_in), args.check)
    except (AttributeError, LookupError, OSError, TypeError, ValueError) as error:
        # A parse error can quote the file, which may hold credentials.
        parser.exit(1, f"MCP configuration update failed ({type(error).__name__}); file contents are withheld\n")
    print(json.dumps({"changed": changed}))


if __name__ == "__main__":
    main()
