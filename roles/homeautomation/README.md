# ansible-role-homeautomation

Installs [Home Assistant](https://www.home-assistant.io/), related Docker services, and host support tasks. See [Tags](#tags).

[![homeassistant](https://raw.githubusercontent.com/andornaut/homeassistant-ibm1970-theme/main/screenshots/dark-colors-small.png)](https://github.com/andornaut/homeassistant-ibm1970-theme/blob/main/screenshots/dark-colors.png)

## Usage

```bash
make homeautomation
make homeautomation -- --tags frigate
```

## Tags

Optional components require their `homeautomation_install_*` flags, even when selected by tag. See
[Removing a component](#removing-a-component).

| Tag                                                               | Description                                                                                                                                                                              |
| ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [adb_auto_enable](https://github.com/mouldybread/adb-auto-enable) | Installs the newest stable adb-auto-enable release on configured Android TVs that respond to adb. See [Android TV adb](docs/troubleshooting.md#android-tv-adb)                           |
| [avahi](https://avahi.org/)                                       | mDNS reflector between the interfaces in `homeautomation_avahi_interfaces`; installs nothing while that is empty                                                                         |
| bluetooth                                                         | BLE access for the Home Assistant container. No flag; always applied                                                                                                                     |
| customizations                                                    | Marketplace integrations and cards, the compatibility theme, and `frontend.yaml`                                                                                                         |
| docker                                                            | All Docker container tasks                                                                                                                                                               |
| [esphome](https://esphome.io/)                                    | ESP device firmware and dashboard                                                                                                                                                        |
| [frigate](https://github.com/blakeblackshear/frigate)             | Video surveillance with AI detection                                                                                                                                                     |
| [hamcp](https://github.com/homeassistant-ai/ha-mcp)               | Home Assistant MCP server                                                                                                                                                                |
| homeassistant                                                     | [Home Assistant](https://www.home-assistant.io/) and [Mosquitto](https://mosquitto.org/), plus [Govee2MQTT](https://github.com/wez/govee2mqtt) when enabled                              |
| llm                                                               | [llama.cpp](https://github.com/ggml-org/llama.cpp) and [Open WebUI](https://github.com/open-webui/open-webui)                                                                            |
| matter                                                            | [Matter.js](https://github.com/matter-js/matter.js) or [Python Matter Server](https://github.com/matter-js/python-matter-server), and [OTBR](https://openthread.io/guides/border-router) |
| [memryx](https://memryx.com/)                                     | MemryX MX3 AI accelerator drivers                                                                                                                                                        |
| [mosquitto](https://mosquitto.org/)                               | The MQTT broker's config. No flag; also applied by `homeassistant`                                                                                                                       |
| otbr                                                              | Host sysctls the border router needs, gated on either Matter flag. The OTBR container is under `matter`                                                                                  |
| router-kva-sample                                                 | The [router kernel address space sampler](#router-kernel-address-space-sampler), gated on `homeautomation_install_router_kva_sample`                                                     |
| sillytavern                                                       | [SillyTavern](https://docs.sillytavern.app/) with the shared llama.cpp backend                                                                                                           |
| stt_bridge                                                        | Private [Wyoming STT Bridge](#shared-speech-recognition) for chat speech, also applied by `voice`                                                                                       |
| teardown                                                          | Remove the containers and host files of components this host does not install                                                                                                            |
| voice                                                             | [Piper](https://github.com/rhasspy/piper) TTS, [Whisper](https://github.com/OHF-Voice/wyoming-faster-whisper) STT, optional [Wyoming OpenAI Gateway](https://github.com/Archmonger/Wyoming-OpenAI-Gateway) |

## Variables

See [defaults/main.yml](./defaults/main.yml). The ones that need a decision per host:

| Variable                                                               | Purpose                                                                                                                                                                                                 |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `homeautomation_install_*`                                             | One flag per optional service                                                                                                                                                                           |
| `homeautomation_install_wyoming_openai_gateway`                        | Enable the private HTTP speech API on an amd64 host with the voice stack                                                                                                                                |
| `homeautomation_*_uid`                                                 | Fixed uid of each container's service account, distinct across the role                                                                                                                                 |
| `homeautomation_\*_port`                                               | Published host port for a bridge container or listen port for a host-networked service. `homeautomation_homeassistant_port` sets the Docker health check port. See [Container ports](#container-ports). |
| `homeautomation_*_bind*`                                               | Listen addresses of the loopback-bound listeners. See [Container hardening](#container-hardening)                                                                                                       |
| `homeautomation_hamcp_instances`                                       | One entry per [ha-mcp](#ha-mcp) instance                                                                                                                                                                |
| `homeautomation_otbr_device`, `_backbone_if`                           | With Matter: the Thread radio, and the LAN interface (default: the default route's). Asserted                                                                                                           |
| `homeautomation_homeassistant_devices`                                 | Devices passed to the Home Assistant container. See [Notes](#notes)                                                                                                                                     |
| `homeautomation_adb_auto_enable_hosts`                                 | The Android TVs that receive adb-auto-enable                                                                                                                                                            |
| `homeautomation_llamacpp_models`, `_env`, `_model_presets`, `_mmprojs` | See [llama.cpp models and context](#llamacpp-models-and-context)                                                                                                                                        |
| `homeautomation_llamacpp_embed_*`                                      | See [Embeddings](#embeddings)                                                                                                                                                                           |
| `homeautomation_homeassistant_extra_module_urls`                       | Frontend modules to load from `www/`. See [Notes](#notes)                                                                                                                                               |
| `homeautomation_install_marketplace`                                   | Enable Marketplace package convergence after onboarding. Default `false` is bootstrap mode, not converged community content                                                                             |
| `homeautomation_homeassistant_marketplace_token`                       | Administrator token supplied through a credential reference, never a literal in host vars                                                                                                               |
| `homeautomation_homeassistant_marketplace_repositories`                | Desired `{repository, category, version}` entries; `version` defaults to `latest`                                                                                                                       |
| `homeautomation_router_kva_sample_*`                                   | See [Router kernel address space sampler](#router-kernel-address-space-sampler)                                                                                                                         |
| `homeautomation_esphome_username`, `_password`                         | The ESPHome dashboard login. Asserted set unless `homeautomation_esphome_allow_unauthenticated`                                                                                                         |
| `homeautomation_homeassistant_patch_aioruckus_head`                    | Where the Ruckus integration is used: patches aioruckus to send GET instead of HEAD, which aiohttp 3.14+ rejects. WORKAROUND for [aioruckus#14](https://github.com/ms264556/aioruckus/issues/14)        |

## Installed files

| Path                                                                                                  | Purpose                                                                                          |
| ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| `/usr/local/bin/docker_etc_hosts`, `/etc/systemd/system/docker-etc-hosts.service`                     | [docker_etc_hosts](https://github.com/andornaut/docker_etc_hosts). See [Networking](#networking) |
| `/var/docker-volumes/homeautomation/homeassistant/media`                                              | Writable `/media` bind mount for Home Assistant.                                                 |
| `/etc/apparmor.d/docker-ble-policy`                                                                   | The AppArmor profile the Home Assistant container runs under, for BLE                            |
| `/etc/sysctl.d/60-esphome-ping.conf`                                                                  | With ESPHome: `ping_group_range` scoped to the ESPHome gid, for the dashboard's ping             |
| `/etc/sysctl.conf`                                                                                    | With either Matter flag: the OTBR forwarding and router-advertisement sysctls                    |
| `/etc/nftables.d/homeautomation-otbr.nft`, `/etc/systemd/system/homeautomation-otbr-firewall.service` | With either Matter flag: the [OTBR REST API firewall](#otbr-rest-api-firewall)                   |
| `/etc/apt/keyrings/memryx.asc`, `/etc/apt/sources.list.d/memryx.list`                                 | With MemryX: its apt repository                                                                  |
| `/usr/local/bin/router-kva-sample`                                                                    | [Router kernel address space sampler](#router-kernel-address-space-sampler)                      |
| `/etc/cron.d/ansible-role-homeautomation`                                                             | Its hourly cron entry                                                                            |

## Networking

| Mode                                      | Containers                                                  | Detail                                                                                                                                                                    |
| ----------------------------------------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| host                                      | homeassistant, govee2mqtt, esphome, otbr, the Matter server | Need mDNS or LAN broadcast discovery                                                                                                                                      |
| `homeautomation_default` (`br-ha`) bridge | everything else but ha-mcp                                  | Containers reach each other by container name via Docker's DNS. One that must reach a host-networked service uses `extra_hosts: ["host.docker.internal:host-gateway"]`    |
| `homeautomation-<name>_default` bridge    | the ha-mcp instances                                        | One per instance, created by its compose project, so no other container reaches a server that authenticates nobody. `<name>.internal` still resolves from the Docker host |

| Constraint        | Detail                                                                                                                                                                                                                                                                                     |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `.internal` names | Every container resolves from the Docker host as `{container_name}.internal`, via [docker_etc_hosts](https://github.com/andornaut/docker_etc_hosts). A bridge container's name resolves to its bridge IP, so use the internal port: openwebui listens on 8080 and publishes host port 3000 |

### Container ports

The table lists ports inside each container. For a bridge container, `homeautomation_*_port` sets the
published host port. A loopback bind in the table describes that host publication.

| Container          | Network | Port  | Protocol | Description                                                                        |
| ------------------ | ------- | ----- | -------- | ---------------------------------------------------------------------------------- |
| homeassistant      | host    | 8123  | HTTP     | Web UI and API                                                                     |
| esphome            | host    | 6052  | HTTP     | Dashboard                                                                          |
| govee2mqtt         | host    | 8056  | HTTP     | Web UI and API; UDP LAN discovery                                                  |
| otbr               | host    | 8080  | HTTP     | Thread Border Router web UI, loopback only                                         |
| otbr               | host    | 8081  | REST     | Thread Border Router REST API, loopback only by nftables                           |
| matterjs           | host    | 5580  | HTTP/WS  | Web UI and WebSocket API, loopback only                                            |
| pythonmatterserver | host    | 5580  | HTTP/WS  | As matterjs (legacy)                                                               |
| mosquitto          | bridge  | 1883  | MQTT     | MQTT broker                                                                        |
| frigate            | bridge  | 5000  | HTTP     | Web UI (unauthenticated), loopback only                                            |
| frigate            | bridge  | 8971  | HTTPS    | Web UI (authenticated), loopback only                                              |
| frigate            | bridge  | 8554  | RTSP     | RTSP restream, unauthenticated; loopback unless `homeautomation_frigate_bind_rtsp` |
| frigate            | bridge  | 8555  | WebRTC   | WebRTC streams                                                                     |
| llamacpp           | bridge  | 8080  | HTTP     | Web UI and OpenAI-compatible API                                                   |
| llamacpp-embed     | bridge  | 8080  | HTTP     | OpenAI-compatible `/v1/embeddings`, CPU only                                       |
| openwebui          | bridge  | 8080  | HTTP     | Web UI, published on host loopback port 3000                                       |
| sillytavern        | bridge  | 8000  | HTTP     | Role-playing UI, published on host loopback port 8000                              |
| hamcp              | bridge  | 8086  | HTTP     | MCP server                                                                         |
| piper              | bridge  | 10200 | Wyoming  | Text-to-speech, also on host loopback                                              |
| whisper            | bridge  | 10300 | Wyoming  | Speech-to-text, also on host loopback                                              |
| wyoming-openai-gateway | bridge | 8555 | HTTP    | OpenAI-compatible transcription and synthesis using Wyoming servers              |
| wyoming-stt-bridge | bridge | 8080 | HTTP | Chat client speech adapter |

The gateway has no published port and uses the same recognizer and synthesizer as Home Assistant.
Its released image decodes WAV, MP3, FLAC and Ogg Vorbis. Clients recording Opus or AAC need to
normalize audio to a supported format before submitting it to `/v1/audio/transcriptions`.

## Container hardening

Per-service values are in [defaults/main.yml](./defaults/main.yml). Each non-root container uses a fixed uid,
`cap_drop: ALL` and `no-new-privileges`. Containers with bind-mounted data also have a dedicated host account.

| Constraint                                   | Detail                                                                                                                                                                                                                                             |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Loopback listeners                           | The MQTT broker, Wyoming, the Matter WebSocket API, the OTBR web UI, Frigate's RTSP restream and Frigate's unauthenticated UI authenticate nobody, so all bind to loopback. Frigate's authenticated UI and OpenWebUI are reached through the proxy |
| Unauthenticated listeners on every interface | govee2mqtt's HTTP API, whose image hard-codes the listen address. OTBR's REST API does too, and is firewalled to loopback (see [OTBR REST API firewall](#otbr-rest-api-firewall))                                                                  |
| Frigate RTSP from the LAN                    | Home Assistant reaches the restream over the bridge. Set `homeautomation_frigate_bind_rtsp: "0.0.0.0"` only for an RTSP client off the host                                                                                                        |
| Frigate as root                              | s6-overlay needs root, so Frigate keeps it with `cap_drop: ALL` and only `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `FSETID`, `KILL`, `SETGID` and `SETUID` added back                                                                                     |

## llama.cpp models and context

Each model runs in its own `llama-server` child, which defaults to a 4096-token context unless set here:

| Variable                                | Scope       | Holds                                                                                                                                        |
| --------------------------------------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `homeautomation_llamacpp_models`        | one file    | A URL per file. Named shards download to `<model id>/`. Unbound v1.4 loads its IQ4_XS backbone with the BF16 engram through `ple`            |
| `homeautomation_llamacpp_env`           | every model | `LLAMA_ARG_CTX_SIZE` (per-request context), `LLAMA_ARG_N_PARALLEL: "1"` (one slot) and `LLAMA_ARG_MODELS_MAX: "1"` (models resident at once) |
| `homeautomation_llamacpp_model_presets` | one model   | Any `llama-server` long option. A section name must match the model id: the file name without `.gguf`, or a split model's directory          |
| `homeautomation_llamacpp_mmprojs`       | one model   | A vision projector URL per model id, downloaded as `<model id>.mmproj.gguf` and named as that model's `mmproj`                               |

| Constraint             | Detail                                                                                                                                                                                                               |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Context ceiling        | `LLAMA_ARG_CTX_SIZE` must not exceed the smallest model's native training context. A model that cannot fit it in VRAM sets a lower `c` in its own preset                                                             |
| KV cache sizing        | Only full-attention layers hold KV cache, so a hybrid model needs far less per token than its parameter count suggests. Size a model as weights + KV, plus its projector unless `no-mmproj-offload`, against the GPU |
| Cache quantization     | Quantize the cache (`cache-type-k`, `cache-type-v`, which need `flash-attn = on`) before reducing context. Keep `cache-type-k` the higher precision of the two                                                       |
| `LLAMA_ARG_MODELS_MAX` | `1` because Qwen4 plus its cache leaves little room on a 16GB GPU. At 1 a request naming a different model costs an unload and reload                                                                                |
| Preset keys            | Some command-line options are rejected in a preset, `reasoning-effort` and `n-parallel` among them. A rejected key stops the container from starting                                                                 |
| Split models           | The router lists a subdirectory as one model, its id the directory name, loaded from the first shard; at the top level each shard would be listed alone. The projector stays at the top level, named in the preset   |

### Roleplay models

The model router also serves these text models with Q8_0 key and value caches and Flash Attention.
The presets account for GPU memory on a 16 GiB GPU and leave room for the desktop.

| Model                                                                                                                                        | Context       | GPU offload                                                                                       | Sampler guidance                                                                     |
| -------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| [Gemma 4 Vain 26B A4B IQ4_XS](https://huggingface.co/Ozili/Gemma-4-Vain-26B-A4B-GGUF)                                                        | 65,536 tokens | All layers, experts of the first 6 on CPU. Sliding-window attention bounds most cache allocation. | Temperature 0.7, min-p 0.05, top-p 0.95, repetition penalty 1.05, DRY multiplier 0.8 |
| [Painted Fantasy v4.1 24B Heretic v2 Q4_K_M](https://huggingface.co/llmfan46/MS3.2-PaintedFantasy-v4.1-24B-ultra-uncensored-heretic-v2-GGUF) | 32,768 tokens | 30 of 40 layers. The full-attention cache needs about 2.7 GiB.                                    | Temperature 0.8, min-p 0.05, top-p 0.95                                              |

### SillyTavern

Enable `homeautomation_install_sillytavern` alongside `homeautomation_install_llm`.
The web UI listens on `http://localhost:8000` by default. Its published port is loopback-only,
and the application whitelists the Docker gateways and loopback addresses. Set
`homeautomation_sillytavern_check_forwarded_client: false` when the loopback port is
published through a local NGINX proxy that enforces trusted-network access. The application
continues to check the direct Docker peer.

Set `homeautomation_sillytavern_basic_auth` to a `username` and `password` mapping in private
inventory to enable SillyTavern's native shared HTTP Basic Auth. An empty mapping lets the
application use its existing authentication settings. The HTTPS proxy forwards the Authorization
header, and SillyTavern checks the credentials for every request, including static assets.
Existing user accounts and the direct-peer whitelist still apply. The credentials are passed as
container environment variables, with Ansible output suppressed for the authenticated container task.

The initial per-user settings select Chat Completion, the Custom (OpenAI-compatible)
endpoint `http://llamacpp:8080/v1`, and `homeautomation_sillytavern_default_model`, which
defaults to the LibreChat model. The shared server provides model discovery, inference and
its existing context limits. SillyTavern keeps its own chats, characters, settings and
extensions in persistent volumes. Role runs preserve existing user settings. Automatic
extension model downloads are disabled.

### Shared speech recognition

Enable `homeautomation_install_wyoming_stt_bridge` alongside
`homeautomation_install_voice` and `homeautomation_install_wyoming_openai_gateway`.
The role pulls the latest published [Wyoming STT Bridge](https://github.com/andornaut/wyoming-stt-bridge) container image on each run.
The bridge normalizes browser recordings and exposes both the OpenAI and KoboldCpp
transcription APIs privately on the shared Docker network. Home Assistant, LibreChat and
SillyTavern use the same Wyoming speech recognizer.

LibreChat uses the OpenAI-compatible transcription URL when external STT is selected.
It also uses the bridge for external text-to-speech, which converts Piper's WAV audio to MP3
for LibreChat's streaming player. The default voice is Amy, shared with Home Assistant.
`homeautomation_librechat_tts_voices` also includes Cori and Ryan by default, and its first
entry is the default selection.

The role installs the pinned official [Speech Recognition extension](https://github.com/SillyTavern/Extension-Speech-Recognition)
globally in SillyTavern and preconfigures its KoboldCpp provider for a fresh default-user profile. Existing
profiles retain their settings. Enable the extension's KoboldCpp provider and set its
KoboldCpp URL to `http://wyoming-stt-bridge:8080` in the Text Completion API connection
settings, then return to the existing Chat Completion connection. The role leaves unmanaged
extension copies and profile choices intact.

SillyTavern logs transcript content at DEBUG. With the bridge enabled, the role sets
`homeautomation_sillytavern_speech_log_level` to INFO by default. WARN (2) and ERROR (3)
can be set on the host.

### Conversation agent

Assist talks to llama.cpp through the built-in
[llama.cpp integration](https://www.home-assistant.io/integrations/llama_cpp) (Home Assistant 2026.8 and later):
Settings > Devices & services, URL `http://llamacpp.internal:8080/v1`, the trailing `/v1` required. Every model in
the models directory is listed, so several agents can run different models. Models stay listed until their files
are removed. The role deletes only explicitly retired models absent from its model lists and presets.
An agent sees only entities exposed to Assist, and does not fire
[sentence triggers](https://www.home-assistant.io/docs/automation/trigger/#sentence-trigger).

### Frigate descriptions

In Frigate's [GenAI configuration](https://docs.frigate.video/configuration/genai/genai_config), assign the `descriptions`
role to an `openai` provider using GPT-6 Luna (`gpt-6-luna`) and `runtime_options: {reasoning_effort: none}`. Preserve the
existing chat and other role assignments. Set the provider's `api_key` to `"{FRIGATE_OPENAI_API_KEY}"`, and supply
`FRIGATE_OPENAI_API_KEY` in `homeautomation_frigate_env` from the broker's `openai_api_key` reference.

### LibreChat

Enable `homeautomation_install_librechat` on an LLM host. Set `homeautomation_librechat_url` to the existing
HTTPS chat address and proxy to LibreChat's loopback port 3080 after creating the first account. Open WebUI
has its own data and keeps port 3000. Point the same proxy back to port 3000 to switch back.

Set `homeautomation_install_librechat_image_generation: true` to add the local Images MCP tool to the default
model preset. Stable Diffusion XL generates on the CPU over a private Docker network. Attach a photo to the
Unbound chat for vision, or ask the model to generate an image to invoke the Images tool.

LibreChat uses the local llama.cpp model catalog and its separate embedding service for document search.
The default model is `homeautomation_librechat_default_model`. Brave Search runs as an MCP tool with the
existing `brave_search_api_key` reference. The default model preset always includes the `fetch_url` MCP tool to read public
HTTP(S) pages directly. The fetch service uses a separate network, accepts public IPv4 destinations, and
limits downloads to 2 MiB and extracted text to 16,000 characters. The three local databases have no published ports.

Select Playwright in LibreChat's MCP tool picker when a page needs a browser. It reuses the harness
Playwright image with an isolated profile. Its browser network reaches public HTTPS through the fetch
service's egress proxy.

Home Assistant is available in the MCP tool picker. A private proxy exposes a separate entry for
each configured instance. Set `librechat_write: true` on an instance to expose its write tools.
The default is read-only. Enable the ha-mcp containers before deploying the proxy.

Email registration is closed. Create the first administrator account in a private terminal with
`docker exec -it librechat npm run create-user` and enter a nonblank password at the prompt. Open WebUI
accounts, conversations and saved settings remain in Open WebUI.

### Embeddings

`llamacpp-embed` serves `homeautomation_llamacpp_embed_model` at `http://llamacpp-embed.internal:8080/v1/embeddings`,
model id the file name without `.gguf`.

| Constraint      | Detail                                                                                                                |
| --------------- | --------------------------------------------------------------------------------------------------------------------- |
| Own container   | `--embeddings` restricts a server to embeddings, and in the router `LLAMA_ARG_MODELS_MAX` would unload the chat model |
| CPU only        | No devices and no GPU groups, so it never competes with the router for VRAM                                           |
| Input length    | An input must fit one batch: `homeautomation_llamacpp_embed_ctx_size` sets the context and both batch sizes           |
| Models location | Its own directory. In the router's, the embedding model would be listed to Assist and Open WebUI as a chat model      |

## Marketplace community content

Home Assistant's built-in Marketplace (2026.11 or newer) installs the integrations and dashboard cards declared in
`homeautomation_homeassistant_marketplace_repositories`. The default set contains 14 catalog repositories and
needs no Marketplace GitHub connection. Adding a custom repository requires that connection first.

The full role runs Marketplace provisioning after container startup. A `--tags customizations` run requires an
already running, onboarded Home Assistant. The reconciler runs inside its container with aiohttp and receives the
administrator token only through the environment of a `no_log` provisioning task.

| Constraint          | Detail                                                                                                                                                                                                                     |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Onboarding          | Accept the Marketplace warning separately in each instance, signed in as the account that owns the provisioning token. Ansible never accepts it                                                                            |
| Bootstrap           | With `homeautomation_install_marketplace: false`, the role reports that package convergence is disabled and installs no Marketplace content                                                                                |
| Versions            | Omit `version` or set `latest` to install Marketplace's available stable release when absent or an upgrade is pending. A release tag pins that repository; a leading `v` is ignored when comparing installed versions      |
| Check mode          | Reads API state and reports planned package and resource changes without applying them. Requires a reconciler installed by a completed normal run                                                                          |
| Restart             | Integration installs and updates notify the existing Home Assistant restart handler. Coordinate the run with users of the instance; the helper does not restart Home Assistant itself                                      |
| Integration setup   | Marketplace installs packages, not integration config entries. Existing entries are retained; configure new integrations in Home Assistant                                                                                 |
| Removal             | Removing a repository from the desired list or disabling provisioning preserves installed packages, integration entries and devices                                                                                        |
| Dashboard resources | Known card resource URLs are reconciled through the Lovelace API to `/local/community/<repository-name>/<file>`. Plugin provisioning requires storage-mode Lovelace resources; YAML mode is refused before package changes |
| Direct installation | IBM1970 remains installed by Ansible because its repository has no `hacs.json` metadata or catalog entry. Frontend configuration, containers and the aioruckus patch also remain Ansible-owned                             |

## Matter and Thread

| Constraint                                 | Detail                                                                                                                                           |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| At most one Matter server                  | `homeautomation_install_matterjs` or the superseded `homeautomation_install_pythonmatterserver`, asserted not both                               |
| The Matter server must use host networking | mDNS does not cross the Docker bridge: a bridged Matter server resolves no node and every Matter device shows unavailable                        |
| Thread radio flow control                  | OTBR enables hardware flow control for a local device path and disables it for a network radio                                                   |
| Avahi cannot run alongside Matter/Thread   | A second mDNS responder conflicts, so `homeautomation_install_avahi` is asserted off and `avahi-daemon` is masked while either Matter flag is on |

## ha-mcp

[ha-mcp](https://github.com/homeassistant-ai/ha-mcp) exposes Home Assistant to AI assistants over the
[Model Context Protocol](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro). Clients connect to
`http://<name>.internal:8086/mcp`. See [Setup](#setup).

| Constraint                                                                           | Detail                                                                                                                                                                                                    |
| ------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| One instance per Home Assistant an assistant drives, all on the assistant's own host | A remote instance is reached by pointing its `url` at that Home Assistant. No MCP port is published                                                                                                       |
| Instance settings                                                                    | Each entry needs `name`, `uid`, `url`, and `token`. Use a credential reference for `token`. Choose a unique `name` and a unique `uid` above 10000. The name identifies the container and service account. |
| Any local account on the host can reach it                                           | ha-mcp authenticates nobody, so any process on the host can act on Home Assistant with that instance's admin token                                                                                        |

## Router kernel address space sampler

`homeautomation_install_router_kva_sample` installs an hourly cron job that reads `vm.kvm_free` from a pfSense
router over ssh and writes it to `homeautomation_router_kva_sample_entity_id`, using the token of the
`homeautomation_router_kva_sample_container` ha-mcp container. It belongs to this role rather than `router`: it runs
on the Home Assistant host, needs an ha-mcp container and writes an entity, the router being only its data source.

| Constraint                                      | Detail                                                                                                                                     |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Runs as `homeautomation_router_kva_sample_user` | That account needs the key that reaches the router and membership in the docker group                                                      |
| 32-bit routers only                             | The kernel map only shrinks over an uptime. At zero, rule changes silently stop loading until a reboot. An amd64 router never reaches zero |
| Unchanged readings                              | A steady figure updates only `last_reported`, so a working sampler looks stale in the UI                                                   |
| Threshold                                       | Set in a Home Assistant automation, not here                                                                                               |

## Removing a component

Clearing a `homeautomation_install_*` flag removes the component on the next run: the containers and
host files `homeautomation_teardown` ([vars/main.yml](./vars/main.yml)) lists for it are deleted, such
as the `ping_group_range` sysctl drop-in ESPHome needs. An ha-mcp instance dropped from
`homeautomation_hamcp_instances` has its container removed the same way.

| Not removed               | Why                                                                                                                                                         |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Volumes                   | They hold the only copy of a service's data. Delete by hand, noting that some hold credentials: ESPHome's `secrets.yaml` carries the wifi and OTA passwords |
| Home Assistant, Mosquitto | No flag; always configured                                                                                                                                  |
| Avahi                     | A host package, not a container. Masked, not removed, when a Matter flag is on                                                                              |
| MemryX                    | The DKMS driver and apt sources are not reversed                                                                                                            |
| adb-auto-enable           | It is installed on the sets rather than on this host: `adb uninstall com.tpn.adbautoenable`                                                                 |
| OTBR sysctls              | Forwarding and router-advertisement acceptance stay in `/etc/sysctl.conf` when both Matter flags are cleared                                                |
| Service accounts          | Each container's host account and group stay, so its uid cannot be reused until the account is deleted with `userdel`                                       |
| router-kva-sample         | Clearing its flag removes the cron entry; `/usr/local/bin/router-kva-sample` stays                                                                          |

## OTBR REST API firewall

The OTBR REST API (`homeautomation_otbr_rest_port`) authenticates nobody and exposes the Thread network key. With
either Matter flag on, an nftables table drops TCP to that port unless it arrives on `lo`, without touching Docker's
tables. It is removed when both Matter flags are cleared.

Add the `otbr` integration by hand with the URL `http://127.0.0.1:8081` (or `localhost`): a LAN address is dropped.

## Notes

| Constraint           | Detail                                                                                                                                                                                                                                                                            |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `configuration.yaml` | Hand-maintained per host, except the `frontend:` key: `!include frontend.yaml`, written from [templates/frontend.yaml.j2](./templates/frontend.yaml.j2)                                                                                                                           |
| Frontend modules     | `homeautomation_homeassistant_extra_module_urls` loads modules before dashboard rendering, including `/local/community/lovelace-card-mod/card-mod.js`. Dashboard card resources are registered separately                                                                         |
| Config ownership     | Everything under `config/` is root-owned, so edit through the container: `docker exec homeassistant <cmd>` runs as root with the config at `/config`                                                                                                                              |
| Device paths         | `homeautomation_homeassistant_devices` and a `/dev` `homeautomation_otbr_device` go to Docker unchanged, so name a `/dev/serial/by-id/` link. Docker resolves it at each container start and exposes it at the same path inside, which is the path to configure in Home Assistant |
| `.storage/`          | Home Assistant caches these files and rewrites them on shutdown. Stop it before editing one and start it after, or the edit is overwritten                                                                                                                                        |
| Dashboards           | `.storage/lovelace*`, cached the same way. Prefer [ha-mcp](#ha-mcp)'s `ha_config_set_dashboard`, which writes one without stopping anything and takes effect immediately                                                                                                          |

## Setup

### Marketplace

1. Start Home Assistant and complete administrator onboarding with Marketplace provisioning disabled.
1. Open Marketplace in each instance and accept its warning using the provisioning token's account.
1. Supply that instance's administrator token through `homeautomation_homeassistant_marketplace_token`, enable
   `homeautomation_install_marketplace`, then run `make homeautomation -- --tags customizations`.

### ha-mcp

1. Generate a long-lived access token in Home Assistant: Profile > Security > Long-lived access tokens > Create token
1. Set `homeautomation_install_hamcp: true` and add an entry to `homeautomation_hamcp_instances` in host vars
1. Run `make homeautomation -- --tags hamcp`, and verify with `docker logs <name>`

### Nginx

Configure reverse proxies with the [letsencrypt_nginx](../letsencrypt_nginx/defaults/main.yml) variables. A site
without `trusted_networks` or `permit_untrusted_networks` answers only localhost (see
[Access control](../letsencrypt_nginx/README.md#access-control)); replace the placeholder CIDR with the LAN's:

```yaml
letsencrypt_nginx_websites:
  # 8971, Frigate's authenticated port. Its unauthenticated one has no login and
  # is bound to loopback for that reason; proxying it publishes the camera UI.
  # 8971 serves TLS, with a self-signed certificate by default.
  - domain: frigate.example.com
    trusted_networks: [192.168.1.0/24]
    proxy_port: 8971
    proxy_https: true
    websocket_paths:
      - /live/jsmpeg
      - /live/mse/api/ws
      - /live/webrtc/api/ws
  - domain: ai.example.com
    trusted_networks: [192.168.1.0/24]
    proxy_port: 3000
    websocket_paths:
      - /ws/socket.io
  - domain: ha.example.com
    trusted_networks: [192.168.1.0/24]
    proxy_port: 8123
    websocket_paths:
      - /api/websocket
```

Home Assistant answers a proxied request with 400 unless `configuration.yaml` sets `http:` `use_x_forwarded_for: true`
and `trusted_proxies: [127.0.0.1, ::1]`: nginx runs on the host network and connects from localhost.

### Android TV adb

Each TV needs a one-time pairing read off its screen. See
[Android TV adb](docs/troubleshooting.md#android-tv-adb).

## Operations

### Home Assistant

```bash
docker exec homeassistant hass --config /config --script check_config
```

## Documentation

| Document                                           | Contents                                                                                                                                           |
| -------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| [docs/hardware.md](docs/hardware.md)               | Device setup, Matter pairing, firmware flashing                                                                                                    |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Marketplace, Android TV adb, Avahi and Google Cast, EnvisaLink credentials, Frigate, MemryX, Coral.ai, Reolink, entity cleanup, dependency pinning |
| [docs/references.md](docs/references.md)           | Integrations, custom cards, LLM and voice links                                                                                                    |
