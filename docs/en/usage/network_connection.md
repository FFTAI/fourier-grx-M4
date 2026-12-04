---
layout: default
title: Network Connection and Remote Login
parent: Usage Guide
nav_order: 5.5
has_toc: true
nav_exclude: true
---

# Network Connection and Remote Login

* TOC
{:toc}

This page is intended for on-site deployment and debugging personnel and explains how to share a laptop/tablet's WiFi (or a phone's mobile network) to a wired Ethernet port when no router or wireless-to-wired bridge is available, so the robot's controller computer has network access, and how to log in to the controller via the web terminal or SSH; it applies to firmware installation, firmware updates, and on-site debugging.

## Purpose and Prerequisites

The controller computer typically has a single wired port that carries two kinds of traffic: the actuator LAN and, when needed, internet access (downloading packages, running `fourier-grx update`). See [Joint Sequence](/fourier-grx-M4/docs/en/reference/joint_sequence) for the actuator address range. When no on-site router can provide both internet access and a same-subnet connection, sharing a portable device's connection is the most direct option.

Compatibility: system images from `20260805` onward automatically configure the static IP `192.168.137.220/24` after flashing and include a web terminal on port `7681`; earlier images default to DHCP on the wired network and switch to a static IP after the first-time installation. See the [changelog](/fourier-grx-M4/docs/en/changelog) for version differences.

Windows Internet Connection Sharing (ICS) always uses the `192.168.137.0/24` subnet with the host at `192.168.137.1`, which is the same subnet as that static address; Method 1 therefore needs no subnet changes.

| Item | Requirement |
|------|-------------|
| Sharing device | Laptop or tablet with WiFi and a wired port; use a USB-to-Ethernet adapter if there is no built-in port |
| Cable | Ethernet cable between the sharing device and the controller's port |
| Robot | Powered on, with its current network mode known; see [DHCP and Static IP](#dhcp-and-static-ip) |
| Permissions | Administrator or root rights to change network sharing settings |

## Method 1: Share the Network from a Windows PC

1. Connect the laptop's **wired Ethernet port** (or a USB-to-Ethernet adapter) to the Ethernet port of the robot's controller computer with an Ethernet cable.
2. Open **Settings → Network & Internet → Dial-up / Change adapter options** (or Control Panel → Network and Sharing Center → Change adapter settings).
3. Find the **WiFi connection currently in use**, right-click it → **Properties**.
4. Switch to the **Sharing** tab and check **"Allow other network users to connect through this computer's Internet connection"**.
5. In the "Home networking connection" dropdown below, select the **Ethernet (wired) connection** that connects to the robot, then click **OK**.
6. Once sharing takes effect, the Ethernet adapter's IP becomes `192.168.137.1`, and a DHCP service assigns `192.168.137.x` addresses to devices in that subnet that use DHCP.

> ⚠️ **Caution**: The adapter selected in step 5 must be the one actually connected to the robot. On a PC with multiple wired ports or virtual adapters, choosing the wrong one prevents connectivity.

## Method 2: Share the Network from a macOS PC

1. Connect the Mac to the Ethernet port of the robot's controller computer using a USB-to-Ethernet adapter (most MacBooks have no built-in Ethernet port).
2. Open **System Settings → General → Sharing** (on older macOS versions: **System Preferences → Sharing**).
3. Click **Internet Sharing**, set "Share your connection from" to **Wi-Fi**, and check the option corresponding to the **Ethernet adapter** under "To computers using".
4. Turn on the toggle in the upper-right corner to enable Internet Sharing.

> ℹ️ macOS Internet Sharing usually assigns addresses in the `192.168.2.x` subnet, which is not the same subnet as the robot's default static address. Use Method 1 instead, or temporarily configure the Mac's Ethernet adapter as `192.168.137.1/24` before connecting.

## Method 3: Phone USB Tethering

Use a phone as the upstream network when no laptop is available or its wired port is in use, then share that connection to the robot's port with Method 1 or Method 2.

Prerequisites:

- The phone supports USB tethering (common on Android under **Settings → Network & internet → Hotspot & tethering**; on iPhone it is **Personal Hotspot**).
- Use a USB cable that supports data transfer, not a charge-only cable.

1. Enable mobile data, connect the phone to the sharing device with the USB cable, turn on USB tethering, and confirm that the sharing device has internet access.
2. Windows: right-click the network adapter that represents the phone (instead of the WiFi connection in step 3 of Method 1), then follow steps 4–6 of Method 1.
3. macOS: open **System Settings → General → Sharing → Internet Sharing**, select the phone's interface as the source and the Ethernet adapter as the destination, then enable sharing.
4. On macOS, if the assigned subnet is not `192.168.137.x`, configure it manually as described in Method 2; no action is needed on Windows.

> ℹ️ Some phones or operating systems do not allow USB tethering to be used as a sharing source. If the phone adapter is not listed in the sharing settings, use Method 1 instead.

## Verifying Connectivity

Run `ping` from the sharing device against the robot's address. With a static IP, this is `192.168.137.220`:

| System | Command |
|--------|---------|
| Windows (PowerShell / CMD) | `ping 192.168.137.220` |
| macOS / Linux (Terminal) | `ping 192.168.137.220` |

Replies confirm that the link and address are correct; continue to login.

If requests time out or the host is unreachable, follow [Troubleshooting](#troubleshooting). If the fixed address does not reply, use [DHCP and Static IP](#dhcp-and-static-ip) to identify the network mode and scan for the actual address.

## Web Terminal Login

On images that include the web terminal service, no SSH client is required once the network is connected. Open this address in a browser:

```text
http://192.168.137.220:7681
```

Log in as prompted; the username and password are the same as for SSH. Earlier images do not include this service; use SSH in the next section.

## SSH Login

```bash
ssh cat@192.168.137.220
```

| Item | Value |
|------|-------|
| Username | `cat` |
| Password | `temppwd` |

On the first connection, confirm the remote host fingerprint by entering `yes`:

```text
The authenticity of host '192.168.137.220 (192.168.137.220)' can't be established.
...
Are you sure you want to continue connecting (yes/no/[fingerprint])?
```

A rejected connection caused by a changed fingerprint is covered in [Host Key Changed](#host-key-changed).

## Troubleshooting

### Ping Fails

Check in this order:

| Order | Check | Action |
|-------|-------|--------|
| 1 | Cable | Confirm both ends are seated and the cable is connected to the controller computer's port |
| 2 | Sharing target adapter | On a Windows PC with multiple wired or virtual adapters, confirm step 5 of Method 1 selected the adapter actually connected to the robot |
| 3 | Sharing is active | Confirm Windows sharing is active (step 6 of Method 1); if not, disable and re-enable sharing |
| 4 | Shared subnet | On macOS, handle the subnet difference as described in Method 2 |
| 5 | Network mode | Use [DHCP and Static IP](#dhcp-and-static-ip) to identify the mode and obtain the actual address |
| 6 | IPv6 | For DNS failures, timeouts, or intermittent stutter, see [IPv6](#ipv6) |

### Host Key Changed

Re-flashing the system image or reinstalling the system changes the controller computer's SSH host key. The next connection to the same IP is refused because the locally recorded key no longer matches, with a warning like:

```text
WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!
...
Someone could be eavesdropping on you right now (man-in-the-middle attack)!
```

The warning is expected after a re-flash or reinstall. Once you have confirmed that is the case, clear the old local entry and reconnect:

```bash
ssh-keygen -R 192.168.137.220
ssh cat@192.168.137.220
```

In any other case, investigate a possible man-in-the-middle attack before clearing the entry.

### IPv6

After a Windows host shares its network, if DNS failures, communication timeouts, or intermittent stutter occur during robot operation, disable IPv6 on the wired adapter connected to the robot. Steps and PowerShell commands are in [Disable IPv6 on the Windows Host's Wired Adapter](/fourier-grx-M4/docs/en/faq/network#disable-ipv6-on-the-windows-hosts-wired-adapter).

### DHCP and Static IP

When the device is in DHCP mode (a first-time installation has not been completed, or a temporary switch was not reverted), `192.168.137.220` does not respond. Scan for the actual address from the Windows sharing device:

1. Run [`network_scanner.ps1`](/fourier-grx-M4/assets/scripts/network_scanner.ps1). The script reads the local ARP table and lists devices in the `192.168.137.x` subnet; if it fails to load or finds nothing, see [System Flashing Issues](/fourier-grx-M4/docs/en/faq/flash_image).
2. Replace `192.168.137.220` in the login commands with the discovered address.

To temporarily switch to DHCP for internet access, or restore a static IP, use the `nmcli` commands in [Network Configuration](/fourier-grx-M4/docs/en/faq/network#external-network-access). The switch restarts NetworkManager and drops the SSH session.

## Related Links

- [Firmware Installation](/fourier-grx-M4/docs/en/quickstart/firmware_install): complete installation procedure for a brand-new device
- [Firmware Update](/fourier-grx-M4/docs/en/quickstart/firmware_update): version upgrade procedure for an already-installed device
- [Image Flashing](/fourier-grx-M4/docs/en/quickstart/flash_image): system image flashing procedure and the `network_scanner.ps1` download
- [Communication Interface](/fourier-grx-M4/docs/en/reference/communication): recommendations for network communication between the robot and the SDK
