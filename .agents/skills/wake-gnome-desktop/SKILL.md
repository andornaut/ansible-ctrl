---
name: wake-gnome-desktop
description: Wake the GNOME desktop in the Ansible Control inventory over Wake-on-LAN and verify SSH access. Use when asked to wake that desktop or to recover access when it may be suspended.
---

# Wake the GNOME desktop

Only the wired (Powerline) interface wakes the desktop. The inventory FQDN resolves to its Wi-Fi address, which answers
once Wi-Fi has reassociated after the resume. The nightly backup wakes the same desktop, so its settings name the target.

1. Find the `[desktop]` member whose `host_vars` sets `desktop_environment: gnome`, and read its SSH user and FQDN from `hosts`. In the `rsnapshot_hosts` entry for that host, in `host_vars`, read `wake`: the `router`, `broadcast` and `mac`. Stop if there is no such entry.
2. Try SSH to the FQDN with `BatchMode=yes` and a short `ConnectTimeout`. If it answers, the desktop is awake.
3. Send a wake packet only when the operator has authorized waking the desktop. The controller's own broadcast does not reach the wired subnet, so send it from the router:

   ```sh
   ssh -o BatchMode=yes "$router_destination" /usr/local/bin/wol -i "$broadcast" "$mac"
   ```

4. Retry SSH for up to two minutes. Then send one more packet and retry once more.
5. If the FQDN still does not answer, Wi-Fi may be down while the desktop is awake. Find the wired address on the router: in its DHCP static mappings, the desktop's hostname with an interface suffix. Read only `config_get_path("dhcpd/{$interface}/staticmap", [])` from its PHP configuration, because the rest holds credentials. Connect through the router, keeping the FQDN as the host-key identity:

   ```sh
   ssh -o BatchMode=yes -o ConnectTimeout=7 -o StrictHostKeyChecking=yes \
     -o "HostKeyAlias=$desktop_fqdn" -o "HostName=$wired_ip" \
     -J "$router_destination" "$desktop_user@$desktop_fqdn" true
   ```

6. Report whether SSH answered, or that a packet was sent and SSH remains unavailable. A sent packet alone does not establish that the desktop resumed.

The wired interface needs `Wake-on: g` and `wakeonlan: true` in netplan. If a wired packet does not wake the desktop, check whether the firmware permits PCIe wake from S3. Firmware updates can reset **Resume By PCI-E Device** and **ErP Ready**. Leave firmware and network configuration changes to a separate request.

If Wi-Fi stays `unavailable` after a resume and the kernel logs `failed to resume core: -110` from `ath12k`, the WCN7850
is wedged. A driver reload or a warm reboot does not reset it, and can leave the card off the PCIe bus. Only removing AC
power (PSU off, press the power button, wait about 30 seconds) resets it. Report it to the operator rather than rebooting.
