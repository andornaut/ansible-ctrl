# Initialize Retroid Pocket

Task: initialize-retroid-pocket
Owner: maintainer
Approved: 2026-12-06

## Approved scope

Add a project setup skill and a reusable nonsecret app manifest to reproduce the current Retroid environment on a new model, including the Duo.

## Verification

Run the stock lint and test containers. Check the skill and manifest structure, resolve local links, and follow exact-commit CI.

## Outcome

The setup skill uses an Obtainium app manifest, a model-specific profile copy, and the existing handheld sync command. It documents app setup, transferable data, and play verification.
