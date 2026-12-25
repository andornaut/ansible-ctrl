---
title: Local models
read-when: You change the llama.cpp models, their presets, the default model or the Frigate description provider
updated: 2026-12-24
---

## Current state

One llama.cpp container in router mode serves every local chat and vision model to Home Assistant, LibreChat,
SillyTavern, Open WebUI and the agent tools. It keeps one model in GPU memory at a time. A second, CPU-only container
serves embeddings. The role downloads the files that `homeautomation_llamacpp_models` and
`homeautomation_llamacpp_mmprojs` name, then writes the presets. See
[llama.cpp models and context](../../roles/homeautomation/README.md#llamacpp-models-and-context) and
[Embeddings](../../roles/homeautomation/README.md#embeddings).

## Decisions

- The role defaults name one model for both chat and images, so that neither use unloads the other's model (ac-0080).
- The public defaults stay general purpose. A site's own models, presets, projectors and default chat model go in
  private host inventory (ac-0062, [llama.cpp](../../roles/homeautomation/README.md#llamacpp-models-and-context)).
- The public role does not name a site's own models or describe their use (ac-0062).
- A default model's weights and its vision projector are pinned to the same upstream commit (ac-0080).
- The preset file is written after the downloads succeed, because the router reads it at startup (ac-0030,
  [docker_llm.yml](../../roles/homeautomation/tasks/docker_llm.yml)).
- Frigate's `descriptions` role uses OpenAI's GPT-6 Luna without reasoning, with the key from the broker. Its chat role
  keeps its own provider (ac-0052). See
  [Frigate descriptions](../../roles/homeautomation/README.md#frigate-descriptions).

## Limits

- The default model was chosen without loading it: only its download addresses and the matching model IDs were checked
  (ac-0080).
- Removing a model from the lists leaves its files on the host, and the router still lists it until they are deleted
  ([Conversation agent](../../roles/homeautomation/README.md#conversation-agent)).
