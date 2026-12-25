---
title: Web sites
read-when: You change NGINX passwords, upload limits or how site names resolve
updated: 2026-12-24
---

## Current state

The `letsencrypt_nginx` role serves every site in `letsencrypt_nginx_websites` over HTTPS. Access is limited to
localhost and the networks and credentials that the site lists, and `permit_untrusted_networks` loosens that
([Access control](../../roles/letsencrypt_nginx/README.md#access-control)). With `letsencrypt_nginx_dns_router` set, the
role also keeps the names directly under that pfSense router's domain on it. See the
[letsencrypt_nginx role](../../roles/letsencrypt_nginx/README.md).

## Decisions

- Password hashes use 1,000 rounds of SHA-512 crypt, the minimum, because NGINX verifies a hash for every authenticated
  request. The former 656,000 rounds added about 100 ms to each one (ac-0061).
- Uploads are limited to 50 MiB on all sites, and a site can set its own `client_max_body_size` (ac-0050).
- The router's names are managed by the web server role, because it holds the site list (ac-0066).
- Each name is listed, without a wildcard, because the router's domain also holds DHCP names. `www` names are left out
  (ac-0066).
- A name that a DHCP reservation, another override or the router itself holds fails the run instead of being replaced
  (ac-0066).

## Limits

- One router can serve one web server only, because two would overwrite each other's names
  ([Site names](../../roles/letsencrypt_nginx/README.md#site-names)).
