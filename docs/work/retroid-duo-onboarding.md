# Clarify Retroid Duo onboarding

Task: retroid-duo-onboarding
Owner: maintainer
Approved: 2026-12-06

## Approved scope

Document USB debugging when the handheld initially exposes MTP only, and the ES-DE game importer and Android Home app setup.

## Verification

Validate the skill frontmatter and local links. Run stock lint and tests, then verify the exact revision in GitHub CI.

## Outcome

The setup checks for a USB debugging transport separately from file transfer, reads the active GPU renderer, and documents the Obtainium import path confirmed on the Duo. The runbook covers ES-DE's built-in Android app importer and selecting ES-DE as the Home app after onboarding.
