---
title: Chat applications
read-when: You change LibreChat, SillyTavern, their tools, logins or proxies
updated: 2026-12-24
---

## Current state

Both are optional. LibreChat is the default web interface and SillyTavern a second one. Both use the shared
[local models](local-models.md) and, with the bridge enabled, the [speech services](speech.md). They listen on loopback,
and are published through NGINX. Open WebUI stays installed beside them with its own data. See
[LibreChat](../../roles/homeautomation/README.md#librechat) and
[SillyTavern](../../roles/homeautomation/README.md#sillytavern).

## Decisions

### LibreChat

- Open WebUI and its data stay, so that pointing the proxy back to it is enough to switch back (ac-0012,
  [LibreChat](../../roles/homeautomation/README.md#librechat)).
- The fetch tool is hidden from the chat's tool picker (`chatMenu: false`). Otherwise the selection saved in a chat
  replaces the default preset's tools and drops it (ac-0025). The image tool is set the same way
  ([librechat.yml.j2](../../roles/homeautomation/templates/librechat.yml.j2)).
- The other tools stay a choice per chat (ac-0025). Playwright and Home Assistant are not in the default preset
  ([librechat.yml.j2](../../roles/homeautomation/templates/librechat.yml.j2)).
- The fetch tool and the browser must not reach private addresses. The browser has no route out except the proxy in the
  fetch service (ac-0021, ac-0022, [LibreChat](../../roles/homeautomation/README.md#librechat)).
- Home Assistant is reached through a private proxy, which forwards only to each instance's read-only tools unless the
  instance sets `librechat_write: true` (ac-0023, ac-0031, [LibreChat](../../roles/homeautomation/README.md#librechat)).
- A change to that proxy's configuration also recreates LibreChat, which otherwise keeps the old tool lists (ac-0032).
- Meilisearch starts with `MEILI_UPGRADE_DB`, because its index is derived from MongoDB and can be upgraded in place
  (ac-0047, [defaults](../../roles/homeautomation/defaults/main.yml)).

### SillyTavern

- The role writes the connection settings only for a new profile. An existing profile's settings belong to the user
  (ac-0048, ac-0056).
- The optional password check is SillyTavern's own, not NGINX's, to avoid NGINX's
  [cost per request](web-sites.md#decisions) (ac-0061).
- NGINX must pass the `Authorization` header on to SillyTavern
  ([SillyTavern](../../roles/homeautomation/README.md#sillytavern)).
- SillyTavern accepts connections only from loopback and the shared Docker network's gateways, and takes the client's
  address only from `X-Real-IP`. NGINX overwrites that header, so a client behind NGINX cannot forge it to avoid the
  login limit (ac-0063).
- `homeautomation_sillytavern_check_forwarded_client` is turned off only where a local NGINX site already restricts the
  networks, because it otherwise refuses clients on other machines (ac-0049, ac-0063).
- The general stylesheet is a global extension, so it applies with every theme and leaves the user's settings alone
  (ac-0062).

## Limits

- LibreChat's MongoDB stays on 8.0 and its PostgreSQL on 15 ([defaults](../../roles/homeautomation/defaults/main.yml)),
  because a version that needs a manual migration is not raised (ac-0047).
