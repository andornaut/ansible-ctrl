# Remove Qwen3.8 from llama.cpp

Task: remove-qwen38
Owner: maintainer
Approved: 2026-12-05

## Approved scope

Remove Qwen3.8-27B-UD-IQ3_XXS from provisioning and reclaim its weights and projector on the controller.

## Verification

Run stock lint and tests. Verify the removal in an isolated Ansible fixture and check the live router after applying.

## Outcome

The retired Qwen3.8 weights and projector occupy 11.9 GB. Qwen4 XS and Qwen3-VL remain provisioned.
