# Use automatic Wyoming speech recognition backend selection

Task: wyoming-stt-auto
Owner: maintainer
Approved: 2026-12-13

## Approved scope

Use the Wyoming server auto backend for English Home Assistant transcription, and verify the selected backend with a live transcription.

## Verification

- Start the installed Wyoming image with the new arguments in an isolated container.
- Verify automatic English backend selection and transcribe a known speech clip.
- Run stock lint and tests, and verify hosted CI on the integrated commit.
- After deployment, verify the live backend and repeat the transcription check.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
