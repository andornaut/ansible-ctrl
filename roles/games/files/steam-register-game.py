#!/usr/bin/env python3
"""Register a program as a non-Steam game, and choose its controller layout, for every account.

Reads STEAM_REGISTER_CONFIG, a JSON document:

    {"steam_dir": "/home/user/.var/app/com.valvesoftware.Steam/.local/share/Steam",
     "app_id": 3000000000,
     "shortcut": {"AppName": "World of Warcraft", "Exe": "\\"/path/game.exe\\"", ...},
     "controller": {"serial": "FXA0000000000", "template": "layout.vdf"},
     "check": false}

`app_id` identifies the shortcut from then on, and Steam starts it as
steam://rungameid/<app_id * 2**32 + 0x02000000>. `shortcut` holds text fields, which are enforced;
the fields it does not name stay as Steam has them. `controller` is optional.

The layout is chosen only where the game has none, so one picked in Steam stays. A Desktop Layout
that names the same template, or one listed in the optional `controller.retired`, goes back to
Steam's default: these templates are for the game alone.

Steam holds these files in memory and writes them when it exits, so a change made while it runs is
lost. With a change to make and Steam running, nothing is written and the exit status is 3.

Prints one line per changed file, or per file that would change with `check`. A file that does not
read back exactly as it was written is refused rather than rewritten.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

DESKTOP_LAYOUT = "413080"
STEAM_RUNNING = 3

MAP, STRING, INT32, UINT64, END = 0, 1, 2, 7, 8

NEW_SHORTCUT = {
    "appid": 0,
    "AppName": "",
    "Exe": "",
    "StartDir": "",
    "icon": "",
    "ShortcutPath": "",
    "LaunchOptions": "",
    "IsHidden": 0,
    "AllowDesktopConfig": 1,
    "AllowOverlay": 1,
    "OpenVR": 0,
    "Devkit": 0,
    "DevkitGameID": "",
    "DevkitOverrideAppID": 0,
    "LastPlayTime": 0,
    "FlatpakAppID": "",
    "tags": {},
}

TOKEN = re.compile(r'\s*(?:"((?:[^"\\]|\\.)*)"|([{}]))', re.DOTALL)


class Uint64(int):
    """A 64-bit value, which the binary format stores with a type of its own."""


def read_binary(data):
    """Parse Steam's binary VDF into nested dicts of str, int and Uint64."""

    def text(pos):
        end = data.index(b"\0", pos)
        return data[pos:end].decode("utf-8", "surrogateescape"), end + 1

    def mapping(pos):
        result = {}
        while True:
            kind = data[pos]
            pos += 1
            if kind == END:
                return result, pos
            key, pos = text(pos)
            if kind == MAP:
                result[key], pos = mapping(pos)
            elif kind == STRING:
                result[key], pos = text(pos)
            elif kind == INT32:
                result[key], pos = int.from_bytes(data[pos : pos + 4], "little"), pos + 4
            elif kind == UINT64:
                result[key], pos = Uint64.from_bytes(data[pos : pos + 8], "little"), pos + 8
            else:
                raise ValueError(f"unknown value type {kind} at byte {pos}")

    return mapping(0)[0]


def write_binary(values):
    def text(value):
        return value.encode("utf-8", "surrogateescape") + b"\0"

    out = b""
    for key, value in values.items():
        if isinstance(value, dict):
            out += bytes([MAP]) + text(key) + write_binary(value)
        elif isinstance(value, str):
            out += bytes([STRING]) + text(key) + text(value)
        elif isinstance(value, Uint64):
            out += bytes([UINT64]) + text(key) + value.to_bytes(8, "little")
        else:
            out += bytes([INT32]) + text(key) + value.to_bytes(4, "little")
    return out + bytes([END])


def read_text(data):
    """Parse a text VDF file into nested dicts of str. Escapes are kept as they are written."""

    def token(pos):
        match = TOKEN.match(data, pos)
        if match is None:
            raise ValueError(f"unexpected text at character {pos}")
        return match[1], match[2], match.end()

    def mapping(pos, nested):
        result = {}
        while data[pos:].strip():
            key, brace, pos = token(pos)
            if brace == "}" and nested:
                return result, pos
            if brace:
                raise ValueError(f"unexpected {brace} before character {pos}")
            value, brace, pos = token(pos)
            if brace == "}":
                raise ValueError(f"no value before character {pos}")
            result[key], pos = mapping(pos, True) if brace else (value, pos)
        if nested:
            raise ValueError("the file ends inside a block")
        return result, pos

    return mapping(0, False)[0]


def write_text(values, depth=0):
    indent = "\t" * depth
    out = ""
    for key, value in values.items():
        if isinstance(value, dict):
            out += f'{indent}"{key}"\n{indent}{{\n{write_text(value, depth + 1)}{indent}}}\n'
        else:
            out += f'{indent}"{key}"\t\t"{value}"\n'
    return out


def lookup(values, name, default):
    """The key of `values` that is `name` in any case, as Steam compares them."""
    return next((key for key in values if key.lower() == name.lower()), default)


def load(path, read, write, empty):
    """The values and bytes of a file, or `empty` and None where it does not exist."""
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return empty, None
    try:
        values = read(data)
        faithful = write(values) == data
    except (ValueError, IndexError) as error:
        sys.exit(f"{path} cannot be read: {error}")
    if not faithful:
        sys.exit(f"{path} would not be written back as it is, so it was left alone")
    return values, data


def text_reader(data):
    return read_text(data.decode("utf-8", "surrogateescape"))


def text_writer(values):
    return write_text(values).encode("utf-8", "surrogateescape")


def with_shortcut(values, app_id, fields):
    root = lookup(values, "shortcuts", "shortcuts")
    entries = values.setdefault(root, {})
    entry = next((e for e in entries.values() if e.get(lookup(e, "appid", "appid")) == app_id), None)
    if entry is None:
        entry = {**NEW_SHORTCUT, "appid": app_id, "tags": {}}
        entries[str(max((int(key) for key in entries), default=-1) + 1)] = entry
    for name, value in fields.items():
        entry[lookup(entry, name, name)] = value
    return values


def with_layout(values, app_id, name, template, retired=()):
    layouts = values.setdefault("controller_config", {})
    # Steam files a non-Steam game's layout under its name in lower case or under its number.
    keys = [name.lower(), str(app_id)]
    if not any(key in layouts for key in keys):
        layouts.update({key: {"template": template} for key in keys})
    if layouts.get(DESKTOP_LAYOUT) in [{"template": ours} for ours in (template, *retired)]:
        del layouts[DESKTOP_LAYOUT]
    return values


def changes(cfg):
    """(path, content) of every file whose content differs from what the config asks for."""
    steam_dir = Path(cfg["steam_dir"])
    accounts = sorted(p for p in steam_dir.glob("userdata/*") if re.fullmatch("[1-9][0-9]*", p.name))
    if not accounts:
        sys.exit(f"{steam_dir / 'userdata'} holds no account: sign in to Steam once, then re-run")
    for account in accounts:
        path = account / "config/shortcuts.vdf"
        values, before = load(path, read_binary, write_binary, {})
        after = write_binary(with_shortcut(values, cfg["app_id"], cfg["shortcut"]))
        if after != before:
            yield path, after
        controller = cfg.get("controller")
        if not controller:
            continue
        path = (
            steam_dir
            / "steamapps/common/Steam Controller Configs"
            / account.name
            / f"config/configset_{controller['serial']}.vdf"
        )
        values, before = load(path, text_reader, text_writer, {})
        name = cfg["shortcut"]["AppName"]
        retired = controller.get("retired", [])
        after = text_writer(with_layout(values, cfg["app_id"], name, controller["template"], retired))
        if after != before:
            yield path, after


def steam_running(proc=Path("/proc")):
    """Whether this account runs Steam, inside a flatpak sandbox or not."""
    for entry in proc.glob("[0-9]*"):
        try:
            if entry.stat().st_uid == os.getuid() and (entry / "comm").read_text().strip() == "steam":
                return True
        except OSError:
            continue
    return False


def write(path, content):
    """Replace a file at once, keeping its mode."""
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(content)
        temporary.chmod(mode)
        temporary.replace(path)
    except BaseException:
        temporary.unlink()
        raise


def main():
    cfg = json.loads(os.environ["STEAM_REGISTER_CONFIG"])
    # All of them before the first write, so a file that is refused leaves the others alone.
    pending = list(changes(cfg))
    if pending and not cfg.get("check") and steam_running():
        print("Steam is running, and would overwrite the change when it exits", file=sys.stderr)
        sys.exit(STEAM_RUNNING)
    for path, content in pending:
        if not cfg.get("check"):
            write(path, content)
        print(path)


if __name__ == "__main__":
    main()
