# Roadmap

Phases 0-2 go in order. After that, pick whatever matters most.

## Phase 0 · Safety ⚠️ (do first)
- [ ] Rotate every password that was committed in plain text: [runbook](runbooks/rotate-exposed-secrets.md).
- [ ] Decide: make the repo private, or rewrite history (needs a force-push to `main`).
- [ ] Back up all app data from the current server before touching anything.
- [ ] Remove the phone batteries safely ([hardware notes](hardware.md#removing-the-battery)).

## Phase 1 · Repository restructure ✅ (this change)
- [x] One folder per concern: `ansible/`, `kubernetes/apps/<stack>/`, `lakehouse/`, `docs/`, `scripts/`.
- [x] Removed duplicate/dead manifests (2× MinIO, 2× Postgres Service, 2× Jupyter, stray files).
- [x] One inventory (was `hosts.ini` + `inventory` with different groups); IPs only there.
- [x] Hard-coded IPs, `/home/andre/...` paths and timezone replaced by `config/homelab.env`.
- [x] All plaintext passwords moved to Secrets (`kubernetes/secrets/secrets.example.yaml`).
- [x] 13 one-off playbooks → 5 roles + 5 playbooks; Termux:Boot autostart instead of a manual script.
- [x] `set_mode.sh` + `manage_server_mode.sh` → `scripts/homelabctl` with label-based profiles.
- [x] CI: kubeconform, Ansible syntax check, shellcheck, plaintext-password guard.

## Phase 2 · Move to the new PC + foundations
- [ ] Migrate the server: [runbook](runbooks/migrate-to-new-server.md).
- [ ] DHCP reservations for every device; Pi-hole as the LAN DNS (`*.home.lan`).
- [ ] Traefik ingress (bundled with k3s) instead of LoadBalancer ports / `hostNetwork`.
- [ ] One namespace per stack.
- [ ] Secrets encrypted in git with **SOPS + age**.
- [ ] Pin image versions; Renovate to bump them.
- [ ] Guest Wi-Fi / VLAN for the TV and IoT devices (if the router supports it).
- [ ] Optional: GitOps with Flux so the cluster follows `main` automatically.

## Phase 3 · Storage server
- [ ] Data disks on the server: ZFS mirror (equal disks) or mergerfs + SnapRAID (mixed).
- [ ] Samba shares for the house; Immich for phone photos.
- [ ] Replace MinIO: its community edition dropped the console and stopped publishing
      images in 2025 (check the current status). Candidates: **Garage** or **SeaweedFS**.
- [ ] Backups (3-2-1): restic/Kopia → external disk + off-site bucket; test a restore.

## Phase 4 · VPN
- [ ] Keep the Tailscale subnet router (works behind CGNAT, no open ports).
- [ ] Use a phone as a Tailscale exit node (Android app).
- [ ] Optional: Headscale to self-host the control server.
- [ ] Optional: WireGuard (wg-easy) only if the ISP gives a public IPv4/IPv6.

## Phase 5 · Gaming
- [ ] CPU/RAM limits on every game server; world backups to the backup job.
- [ ] Friends access via Tailscale share (or playit.gg).
- [ ] **Sunshine** on the gaming PC → **Moonlight** on the TV box.

## Phase 6 · Battery-less phones
- [ ] Dummy-battery power supplies ([hardware notes](hardware.md#powering-the-phone-dummy-battery)).
- [ ] USB-C Ethernet instead of Wi-Fi.
- [ ] Add the third phone (the second S10 from the old example inventory) to `ansible/inventory/hosts.yml`.

## Phase 7 · TV box
- [ ] Old notebook: LibreELEC or Debian + Kodi + Moonlight, managed by an Ansible `tvbox` role.
- [ ] TV factory reset, offline forever.

## Phase 8 · Lakehouse
- [ ] Build `lakehouse-spark` in CI and push to GHCR instead of importing by hand.
- [ ] Point Spark at the new S3 store from Phase 3.

## Phase 9 · Monitoring & power
- [ ] Beszel or Netdata (lighter than Prometheus for one node), Uptime Kuma, ntfy alerts.
- [ ] UPS for server + router + phone power supply.
