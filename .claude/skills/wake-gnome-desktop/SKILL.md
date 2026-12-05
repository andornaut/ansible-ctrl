---
name: wake-gnome-desktop
description: Wake the GNOME desktop in the Ansible Control inventory over Wake-on-LAN and verify SSH access. Use when asked to wake that desktop or to recover access when it may be suspended.
---

# Wake the GNOME desktop

The wired (Powerline) interface is the wake and SSH path. Wi-Fi wake (WoWLAN) is disabled on the desktop, and the
inventory FQDN resolves to the Wi-Fi mapping, which answers only once Wi-Fi has reassociated after the resume.

1. Find the `[desktop]` member whose `host_vars` sets `desktop_environment: gnome`. Read its SSH user and FQDN from `hosts`. Select the pfSense router in `[routers]` for the same site using the FQDN suffix. Send a wake packet only when the operator has authorized waking the desktop.
2. On the router, use its native PHP configuration accessor to look up the static mappings. Over SSH, pass PHP on standard input and load `/etc/inc/config.inc`, `/etc/inc/interfaces.inc`, and `/etc/inc/util.inc`. Iterate `array_keys(get_configured_interface_list())` and read only `config_get_path("dhcpd/{$interface}/staticmap", [])`. Find the alias's own mapping by the inventory alias and its resolved IPv4 address. The wired mapping is the unique same-host mapping on a different interface whose hostname is the alias with an interface suffix. Stop if the target is ambiguous. Keep the MAC on the router and look up addresses again on every invocation.
3. Probe TCP port 22 from the router using the wired mapping's IP. If it answers, the desktop is awake: verify with the SSH command in step 4. Otherwise validate the wired mapping's MAC and IPv4 address, then compute its VLAN broadcast address with `gen_subnet_max(get_interface_ip($interface), get_interface_subnet($interface))`. Run `/usr/local/bin/wol --ipaddr=<broadcast> <mac>` on the router. The controller's broadcast relay does not cover the tagged wired VLAN.
4. Allow about 15 seconds for resume, then SSH over the wired route through the router. Keep the inventory FQDN as the host-key identity.

   ```sh
   ssh -o BatchMode=yes -o ConnectTimeout=7 -o StrictHostKeyChecking=yes \
     -o "HostKeyAlias=$desktop_fqdn" -o "HostName=$wired_ip" \
     -J "$router_destination" "$desktop_user@$desktop_fqdn" true
   ```

5. If SSH still fails, retry it with bounded timeouts, then send one more packet on the wired subnet and retry again. Report whether SSH answered, or that a wake packet was sent and SSH remains unavailable. Packet transmission alone does not establish that the desktop resumed.

The wired interface needs `Wake-on: g` and `wakeonlan: true` in netplan. If a wired packet does not wake the desktop, check whether the firmware permits PCIe wake from S3. Firmware updates can reset **Resume By PCI-E Device** and **ErP Ready**. Leave firmware and network configuration changes to a separate request.

If Wi-Fi stays `unavailable` after a resume and the kernel logs `failed to resume core: -110` from `ath12k`, the WCN7850
is wedged. A driver reload or a warm reboot does not reset it, and can leave the card off the PCIe bus. Only removing AC
power (PSU off, press the power button, wait about 30 seconds) resets it. Report it to the operator rather than rebooting.
