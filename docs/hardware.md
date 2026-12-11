# Hardware notes

## Battery-less phones

Old phones make good always-on ARM workers, but a lithium battery kept at 100%
on a charger 24/7 swells and can catch fire. Running them **without the battery**,
powered by a regulated supply, removes that risk.

### Removing the battery

- **Discharge it first** (use the phone until it's below ~30%). A less-charged cell is less dangerous if damaged.
- Samsung S10 and most modern phones have **glued** batteries. Warm the back glass and
  battery area (~60-80 °C, hair dryer or heat pad), use plastic cards and a few drops of
  isopropyl alcohol under the battery to soften the adhesive.
- **Never** pry with metal, bend, or puncture the cell. If it starts to swell, smoke or
  smell sweet, move it outside onto a non-flammable surface.
- If you're not comfortable doing it, a phone repair shop will do it cheaply.
- Take old batteries to an e-waste/battery collection point. Never put them in the trash.

### Powering the phone ("dummy battery")

- Most phones won't boot on raw power at the battery terminals: they read a thermistor
  (~10 kΩ NTC) or an ID pin. The easiest dummy is the **protection board cut off the old
  battery** (it keeps the connector, thermistor and ID) with the power wires soldered to it.
- Use a **buck converter** (5 V or 12 V in) set to **≈ 4.0 V** (S10 cells are 3.85 V nominal,
  4.4 V max) that can deliver **≥ 3 A** peaks, with short, thick wires. Set the voltage with
  a multimeter **before** connecting the phone.
- One good 5 V / 12 V supply can feed all phones through one converter each.
- **Don't plug a charger into the phone at the same time.** The phone would try to charge
  the converter. For wired networking use a USB-C Ethernet adapter **without** power
  pass-through, and check with a multimeter that the voltage stays put.
- Expect warnings like "battery not detected" or 0% on some models. That's harmless.

### Keeping Android awake and stable

- Termux: disable battery optimisation for Termux and Termux:Boot (Settings › Apps › Battery › Unrestricted).
- Samsung: turn off "Put unused apps to sleep" / "Adaptive battery".
- The `phone_monitor` role installs a Termux:Boot hook that runs `termux-wake-lock` and
  starts the services after every reboot (open Termux:Boot once after installing it).
- Give each phone a DHCP reservation (the inventory relies on fixed IPs).
- Keep them on an open, ventilated shelf: no battery means no thermal mass, and Spark loads them heavily.

| Phone | IP | Termux user | Spark worker |
|---|---|---|---|
| Xiaomi (4 GB) | 192.168.15.101 | u0_a240 | 4 cores / 2 GB |
| Samsung S10 (8 GB) | 192.168.15.98 | u0_a182 | 4 cores / 6 GB |

## The TCL TV ("Linux TV")

TCL TVs run Android TV / Google TV (or Roku/TCL OS) on MediaTek SoCs with a locked
bootloader. No Linux distribution supports them, and flashing custom firmware is the
quickest way to brick the TV. So the plan is to **move the "smart" part out of the TV**:

1. Factory-reset the TV and **skip Wi-Fi setup**. Never give it the Wi-Fi password or a cable.
   (Optional: on the guest network or if it ever goes online, turn off *Viewing Information
   Services* / ACR in its settings, and let Pi-hole block TCL's telemetry domains.)
2. The **old notebook** (after the migration) becomes the TV box on HDMI:
   - **LibreELEC** (Kodi only, boots straight to the TV UI), or **Debian + Kodi** if you also
     want Moonlight and a browser.
   - Jellyfin for Kodi plugin to play from the server.
   - **Moonlight** to stream PC games from a gaming PC running **Sunshine**.
   - A cheap USB/Bluetooth remote, or HDMI-CEC with an adapter (most notebook HDMI ports don't support CEC).
3. Managed from this repo by an Ansible role (`tvbox` group), Phase 7 of the roadmap.

## Server (new PC)

- OS: Debian 13 (or Ubuntu Server LTS), headless, SSH only.
- Give it the old server's DHCP reservation (`192.168.15.9`) so phones, Tailscale routes
  and links keep working (see the [migration runbook](runbooks/migrate-to-new-server.md)).
- Disks: OS on the SSD; data on separate disk(s) mounted at `/srv/homelab`.
  Two equal disks → ZFS mirror. Mixed sizes → mergerfs + SnapRAID. (Phase 3.)
- BIOS: "restore on AC power loss" = **On**, so it comes back after an outage.
- A small UPS for the server, router and the phones' power supply is worth it (Phase 9).
