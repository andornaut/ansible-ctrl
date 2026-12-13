# Generate images locally from LibreChat

Task: librechat-local-images
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Connect the default Unbound preset to private CPU-only Stable Diffusion image generation and verify vision input and generated image output.

## Verification

- Run the stock lint and test containers and verify CI on the integrated commit.
- Run the pinned CPU server and MCP tool in isolation and verify that the output is a PNG.
- After deployment, verify the image tool is in the Unbound preset, generate a test image,
  and send an image to the live Unbound model to check that it can read it.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
