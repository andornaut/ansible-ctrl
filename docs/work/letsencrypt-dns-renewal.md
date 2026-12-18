---
id: letsencrypt-dns-renewal
title: Restore Let’s Encrypt DNS renewal
status: approved
approved: user, 2026-12-07
design: ansible-ctrl
---

## Scope

Restore the missing DNS validation credential through operator custody and verify the scheduled renewal path for affected inventory sites.

## Decisions

None yet.

## References

- Design: [ansible-ctrl](../design/ansible-ctrl.md)

## Verification

`faramir refs` lists `cloudflare_api_key` and `faramir.env` names it. A brokered dry run of
the renewal path for each DNS-01 site in `letsencrypt_nginx_websites` completes the challenge,
and each certificate's expiry is more than 30 days out afterwards.

## Outcome

<!-- Record exact-revision results and evidence when available. -->
