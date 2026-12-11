# Runbook: move the server from the old notebook to the new PC

Goal: the new PC takes over **everything** the notebook runs today, with the same
IP (`192.168.15.9`), so the phones, Tailscale routes and bookmarks keep working.
Afterwards the notebook is wiped and becomes the TV box.

Plan for 1-2 hours of downtime. Do [Phase 0](../roadmap.md#phase-0--safety--do-first) first.

## 1. Prepare the new PC (old server keeps running)

1. Install Debian 13 / Ubuntu Server LTS, enable SSH, create the user `andre`.
2. Mount the data disk(s) at `/srv/homelab` (add to `/etc/fstab`).
3. Note the temporary IP it got (example: `192.168.15.50`).
4. From your workstation, with this repo:
   ```bash
   cd ansible
   ansible-playbook playbooks/server.yml -K -e ansible_host=192.168.15.50
   ```
5. On the new PC, clone the repo (e.g. `/opt/homelab`) and create the local files:
   ```bash
   cp config/homelab.env.example config/homelab.env        # HOMELAB_SERVER_IP=192.168.15.9
   cp kubernetes/secrets/secrets.example.yaml kubernetes/secrets/secrets.yaml   # NEW passwords
   scripts/homelabctl images
   ```

## 2. Stop the old server

On the notebook:
```bash
kubectl scale deploy --all --replicas=0 -n default
kubectl scale deploy --all --replicas=0 -n data-ops
```
Wait until `kubectl get pods -A` shows no app pods (only `kube-system`).

## 3. Copy the data

Run on the **new PC** as root (`rsync -aHAX --numeric-ids` keeps owners such as
Postgres' uid 999). Old paths are on the notebook, new ones under `/srv/homelab`:

| Old path (notebook) | New path (new PC) |
|---|---|
| `~/lakehouse_project/pihole_data/etc-pihole` | `/srv/homelab/network/pihole/etc-pihole` |
| `~/lakehouse_project/pihole_data/etc-dnsmasq.d` | `/srv/homelab/network/pihole/etc-dnsmasq.d` |
| `~/lakehouse_project/media_data` | `/srv/homelab/media/library` |
| `~/lakehouse_project/jellyfin_data/config` | `/srv/homelab/media/jellyfin/config` |
| `~/lakehouse_project/jellyfin_data/cache` | *(skip, rebuilt automatically)* |
| `~/lakehouse_project/torrent_data/config` | `/srv/homelab/media/qbittorrent/config` |
| `~/lakehouse_project/sonarr_data` | `/srv/homelab/media/sonarr` |
| `~/lakehouse_project/prowlarr_data` | `/srv/homelab/media/prowlarr` |
| `~/lakehouse_project/games_data/<game>` | `/srv/homelab/games/<game>` |
| `~/minio_data` | `/srv/homelab/lakehouse/minio` |
| `~/lakehouse_data_postgres` | `/srv/homelab/lakehouse/postgres` |
| `~/lakehouse_data/cloudbeaver` | `/srv/homelab/devtools/cloudbeaver` |
| `~/lakehouse_data/vscode_config` | `/srv/homelab/devtools/vscode` |

Example:
```bash
OLD=andre@192.168.15.9
sudo mkdir -p /srv/homelab/{network/pihole,media/jellyfin,media/qbittorrent,games,lakehouse,devtools}
sudo rsync -aHAX --numeric-ids --info=progress2 $OLD:/home/andre/lakehouse_project/media_data/ /srv/homelab/media/library/
# ...repeat for each row (mind the trailing slashes)
```
(`sudo rsync` from a remote home folder may need `--rsync-path="sudo rsync"` so files
owned by other users, like Postgres', can be read on the notebook.)

Jupyter notebooks inside the `spark-pvc` volume live on the notebook under
`/var/lib/rancher/k3s/storage/pvc-*_default_spark-pvc/`. Copy that folder's contents
somewhere safe now; you'll put it back in step 5.

## 4. Swap the IP

1. Shut the notebook down.
2. In the router, move the `192.168.15.9` reservation to the **new PC's** MAC address
   and give the notebook a new one (e.g. `.20`, as in `ansible/inventory/hosts.yml`).
3. Reboot the new PC and check it got `.9`.

## 5. Bring everything up on the new PC

```bash
scripts/homelabctl secrets
scripts/homelabctl apply
scripts/homelabctl mode media games     # or: dev
scripts/homelabctl status
```
Then copy the saved notebooks into the new `spark-pvc` folder under
`/var/lib/rancher/k3s/storage/` and restart Jupyter (`kubectl rollout restart deploy/jupyter-lakehouse`).

## 6. Check

- [ ] Homepage at `http://192.168.15.9/` shows everything green.
- [ ] Pi-hole answers: `dig @192.168.15.9 example.com`.
- [ ] Tailscale: approve the subnet route again in the admin console if the node changed.
- [ ] Jellyfin libraries play; qBittorrent at `:30803` logs in with the new password.
- [ ] Minecraft world loads.
- [ ] `homelabctl mode dev` → phone workers appear in the Spark UI (`:30080`).

## 7. Retire the notebook as a server

```bash
/usr/local/bin/k3s-uninstall.sh
```
Keep the old data folders for a couple of weeks, then wipe the notebook and turn it
into the TV box (Phase 7).
