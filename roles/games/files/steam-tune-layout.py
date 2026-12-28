#!/usr/bin/env python3
"""Apply personal settings to a Steam controller layout, in place.

Reads STEAM_TUNE_CONFIG, a JSON document:

    {"path": "layout.vdf",
     "activators": {"haptic_intensity": "0"},
     "pad_clicks": {"haptic_intensity": "1"},
     "modes": {"absolute_mouse": {"trackball": "0"}}}

`activators` is set on every activator of every group, `pad_clicks` then on the pads' "click" input
and `modes` in the settings of each group of that mode. A click with a Start_Press gets `pad_clicks`
on that one only, since its other activators fire for the same press. Settings not named stay as the
layout has them, so the layout's bindings and later updates are kept.

A layout without a named mode, or with a pad that has no click, is refused: the settings would
silently have no effect.
"""

import json
import os
import re
import sys
from pathlib import Path

PADS = {"left_trackpad", "right_trackpad"}
TOKEN = re.compile(r'\s*(?:"((?:[^"\\]|\\.)*)"|([{}]))', re.DOTALL)


def read(text):
    """Parse text VDF into a list of [key, value], since a layout repeats keys such as "group"."""

    def token(pos):
        match = TOKEN.match(text, pos)
        if match is None:
            raise ValueError(f"unexpected text at character {pos}")
        return match[1], match[2], match.end()

    def block(pos, nested):
        pairs = []
        while text[pos:].strip():
            key, brace, pos = token(pos)
            if brace == "}" and nested:
                return pairs, pos
            if brace:
                raise ValueError(f"unexpected {brace} before character {pos}")
            value, brace, pos = token(pos)
            if brace == "}":
                raise ValueError(f"no value before character {pos}")
            if brace:
                value, pos = block(pos, True)
            pairs.append([key, value])
        if nested:
            raise ValueError("the file ends inside a block")
        return pairs, pos

    return block(0, False)[0]


def write(pairs, depth=0):
    indent = "\t" * depth
    out = ""
    for key, value in pairs:
        if isinstance(value, list):
            out += f'{indent}"{key}"\n{indent}{{\n{write(value, depth + 1)}{indent}}}\n'
        else:
            out += f'{indent}"{key}"\t\t"{value}"\n'
    return out


def values(pairs, name):
    return [value for key, value in pairs if key == name]


def child(pairs, name):
    return next(iter(values(pairs, name)), [])


def apply(pairs, settings):
    """Set each of `settings` in the "settings" block of `pairs`, which is added where missing."""
    if not settings:
        return
    if not values(pairs, "settings"):
        pairs.append(["settings", []])
    block = child(pairs, "settings")
    for name, value in settings.items():
        entry = next((pair for pair in block if pair[0] == name), None)
        if entry:
            entry[1] = value
        else:
            block.append([name, value])


def activators(group_input):
    return [settings for _, settings in child(group_input, "activators")]


def tune(layout, cfg):
    root = child(layout, "controller_mappings")
    groups = values(root, "group")
    pads = {
        group_id
        for preset in values(root, "preset")
        for group_id, source in child(preset, "group_source_bindings")
        if source.split()[0] in PADS
    }
    missing = set(cfg.get("modes", {})) - {child(group, "mode") for group in groups}
    if missing:
        sys.exit(f"The layout has no group of the mode {', '.join(sorted(missing))}")
    if cfg.get("pad_clicks") and not pads:
        sys.exit("The layout has no trackpad")
    for group in groups:
        for _, group_input in child(group, "inputs"):
            for activator in activators(group_input):
                apply(activator, cfg.get("activators", {}))
        if cfg.get("pad_clicks") and child(group, "id") in pads:
            click = child(child(group, "inputs"), "click")
            clicks = values(child(click, "activators"), "Start_Press") or activators(click)
            if not clicks:
                sys.exit(f"The trackpad group {child(group, 'id')} has no click")
            for activator in clicks:
                apply(activator, cfg["pad_clicks"])
        apply(group, cfg.get("modes", {}).get(child(group, "mode"), {}))


def main():
    cfg = json.loads(os.environ["STEAM_TUNE_CONFIG"])
    path = Path(cfg["path"])
    text = path.read_text(encoding="utf-8")
    layout = read(text)
    if write(layout) != text:
        sys.exit(f"{path} would not be written back as it is, so it was left alone")
    tune(layout, cfg)
    path.write_text(write(layout), encoding="utf-8")


if __name__ == "__main__":
    main()
