# Keep labelled Docker images during disk cleanup

Task: preserve-docker-keep-label
Owner: maintainer
Approved: 2026-12-06

## Approved scope

Exclude unused Docker images carrying the keep label from the weekly image prune and document the rule.

## Verification

Run the stock lint and test containers and confirm the image-prune command passes Docker's negative label filter.

## Outcome

The weekly sweep prunes unused Docker images without the `keep` label.
