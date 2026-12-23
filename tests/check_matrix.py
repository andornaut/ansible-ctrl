#!/usr/bin/env python3
"""Print the playbook integration workflow's job matrix as JSON."""

import json

# The Docker SDK the role requires. The runner ships Docker without it, and a host's first
# run applies the docker role ahead of this playbook.
DOCKER_SDK = "sudo apt-get update && sudo apt-get install --yes --no-install-recommends python3-docker"

MATRIX = (
    {"name": "base", "playbook": "base"},
    {
        "name": "desktop gnome",
        "playbook": "desktop",
        # WORKAROUND: https://bugs.launchpad.net/ubuntu/+source/netplan.io/+bug/2097769
        # Keep the runner's active networkd renderer when desktop packages add a
        # NetworkManager default. Setting the override does not reconfigure the live link.
        "prepare": (
            "if systemctl is-active --quiet systemd-networkd.service; then"
            " sudo netplan set --origin-hint=99-ansible-check network.renderer=networkd;"
            " fi"
        ),
    },
    {"name": "dev", "playbook": "dev"},
    {"name": "docker", "playbook": "docker"},
    {
        "name": "games",
        "playbook": "games",
        # The ROM library the role asserts is mounted, at the path the stub host_vars name.
        # The role reads it and never creates it.
        "prepare": (
            "mkdir -p /tmp/ansible-check/library/_BIOS/retroarch-system-folder /tmp/ansible-check/library/_Thumbnails"
        ),
    },
    {"name": "hobbies", "playbook": "hobbies"},
    {
        "name": "homeautomation",
        "playbook": "homeautomation",
        # The Docker SDK, then the configuration.yaml an operator writes after Home
        # Assistant's first start, carrying the frontend include the role asserts.
        "prepare": (
            f"{DOCKER_SDK} &&"
            " sudo mkdir -p /var/docker-volumes/homeautomation/homeassistant/config &&"
            " printf 'default_config:\\nfrontend: !include frontend.yaml\\n' |"
            " sudo tee /var/docker-volumes/homeautomation/homeassistant/config/configuration.yaml >/dev/null"
        ),
    },
    {"name": "msmtp", "playbook": "msmtp"},
    {
        "name": "webservers",
        "playbook": "webservers",
        "prepare": DOCKER_SDK,
    },
)


# The playbooks no entry applies: they need a second host, hardware, a router or the
# broker's own store, none of which the runner has.
NOT_COVERED = ("faramir", "nas", "router", "rsnapshot", "torrent", "upgrade")

# The roles a covered playbook applies that its entry skips: the tiling window managers, whose
# leg runs past CI's five-minute budget even with the slow tasks skipped.
NOT_COVERED_ROLES = ("bspwm", "niri")


if __name__ == "__main__":
    print(json.dumps({"include": MATRIX}))
