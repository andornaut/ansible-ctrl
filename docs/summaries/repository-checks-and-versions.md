---
title: Repository checks and versions
read-when: You change CI, the check containers, a pinned version or the root README
updated: 2026-12-24
---

## Current state

Every push to a branch runs the lint and test targets in stock containers, and the commit message check. Applying
playbooks to a disposable runner is a separate workflow that is started by hand. Pinned versions follow the newest
supported release, except for the holds below. See [Development](../guides/development.md).

## Decisions

### Checks

- Playbook runs stay out of the routine gate to keep it short. The jobs `Lint` and `Check` must keep their names,
  because the ruleset of `main` requires them (ac-0016, [test.yml](../../.github/workflows/test.yml)). It also requires
  `AI attributions` ([ai-attributions.yml](../../.github/workflows/ai-attributions.yml)).
- The GNOME job keeps the runner's networkd renderer when the desktop packages add a NetworkManager default (ac-0007,
  [check_matrix.py](../../tests/check_matrix.py)).
- `tests/container/stock` is a copy of the file in `github-config-drift`. Change it there first (ac-0047, ac-0067).
- `CHECK_CPUS` lowers the four CPUs that the check containers ask for, so that they run on a smaller machine (ac-0017).
- The Minecraft launcher's window-state check reads all of `xwininfo`'s output, so that the pipeline keeps the command's
  failure status (ac-0043).

### Versions

- A pin moves to the newest supported release. Floating image tags stay floating (ac-0047).
- `.nvmrc` selects the Node of the check containers (ac-0020) and follows the active LTS (ac-0047). `dev_node_version`
  does not: it copies the `.nvmrc` pin of the JavaScript repositories ([dev role](../../roles/dev/README.md#variables)).
- A version that needs a manual migration of an existing volume is not raised (ac-0047).
- Python stays on 3.14 until ansible-lint supports 3.15 (ac-0047).
- Ruby matches the pins of the mdtoc and til repositories (ac-0047).
- The components in `niri_hypr_versions` stay at the newest versions that build with gcc-14, Ubuntu 24.04's CMake and
  the role's own dependencies. gcc-15 would bring a pre-release C++ runtime to Ubuntu 24.04 (ac-0047,
  [niri vars](../../roles/niri/vars/main.yml)).

### Documentation

- The root README is a short index that keeps its old anchors, so that published links still work (ac-0026).
