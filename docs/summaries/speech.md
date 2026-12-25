---
title: Speech
read-when: You change speech recognition, spoken replies or how a chat application reaches them
updated: 2026-12-24
---

## Current state

Whisper turns speech into text and Piper turns text into speech, both on the CPU and both shared with Home Assistant.
LibreChat and SillyTavern do not speak their Wyoming protocol. They call the Wyoming STT Bridge, which converts the
audio and calls the Wyoming OpenAI Gateway, which calls Whisper and Piper. See
[Shared speech recognition](../../roles/homeautomation/README.md#shared-speech-recognition).

## Decisions

- Home Assistant, LibreChat and SillyTavern share one recognizer and one synthesizer (ac-0055, ac-0058).
- LibreChat's spoken replies also go through the bridge, because LibreChat plays MP3 and the gateway returns WAV
  (ac-0058).
- The gateway and the bridge publish no host port (ac-0055, ac-0057). The gateway does not authenticate its callers
  ([defaults](../../roles/homeautomation/defaults/main.yml)).
- The gateway, the bridge and the chat applications must not log what was said. The gateway logs warnings only, and
  SillyTavern's log level is at least INFO while the bridge is on, because its DEBUG output holds transcripts (ac-0055,
  ac-0056).
- The bridge follows its published `latest` image, while the Whisper and gateway images are pinned (ac-0055, ac-0057).
- SillyTavern's speech extension follows the upstream `main` branch, so that SillyTavern can check and update it itself
  (ac-0064).
- The role leaves a copy of that extension alone when it did not install it (ac-0056,
  [docker_sillytavern.yml](../../roles/homeautomation/tasks/docker_sillytavern.yml)).

## Limits

- An existing SillyTavern profile needs the speech provider set by hand, because the role does not change it (ac-0056).
- The role does not refresh voice models that Piper already downloaded. Outdated ones had to be replaced by hand
  (ac-0058, [docker_voice.yml](../../roles/homeautomation/tasks/docker_voice.yml)).
- The gateway runs on amd64 hosts only
  ([docker_wyoming_openai_gateway.yml](../../roles/homeautomation/tasks/docker_wyoming_openai_gateway.yml)).
