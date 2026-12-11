# Architecture

## Decisions

| # | Decision | Why |
|---|---|---|
| 1 | **The new PC is the 24/7 server.** The old notebook becomes the Linux box behind the TV. | The new PC has the CPU/RAM/disk room for storage, games and Spark at once; the notebook has HDMI and low idle power, a good fit for a TV box. |
| 2 | **Single-node k3s** on the server for all services. | Already in use, declarative, easy to rebuild. A second node can join later. |
| 3 | **Phones stay outside Kubernetes**, managed by Ansible over SSH (Termux). | Termux has no root and no cgroups, so phones can't run a kubelet. They run Spark workers and lightweight agents instead. |
| 4 | **The TV is never connected to the network.** | TCL TVs can't be reflashed to Linux safely (locked bootloader, vendor SoC). Offline is the only reliable way to stop its telemetry. A Linux box on HDMI provides the "smart" part. |
| 5 | **One data root** (`HOMELAB_DATA_DIR`, default `/srv/homelab`) for all app data. | Easy to back up, move to bigger disks, or put on ZFS. |
| 6 | **Profiles instead of ad-hoc scripts** (`homelab/profile` label + `homelabctl mode`). | One mechanism to switch dev / media / games load. |

## Topology

```mermaid
flowchart LR
  internet((Internet)) --- router[Home router<br/>192.168.15.1]
  tailnet((Tailscale tailnet)) -. subnet route .- server

  subgraph lan[LAN 192.168.15.0/24]
    router --- server[New PC - homelab-server<br/>k3s · data disks<br/>192.168.15.9]
    router --- p1[Phone: Xiaomi<br/>Termux · Spark worker]
    router --- p2[Phone: S10<br/>Termux · Spark worker]
    router --- tvbox[Old notebook - tvbox<br/>Kodi / Moonlight]
  end
  tvbox == HDMI ==> tv[TCL TV<br/>offline, display only]
  p1 -. spark :30077 .-> server
  p2 -. spark :30077 .-> server
```

The old diagram in [`diagrams/homelab-topology.drawio`](diagrams/homelab-topology.drawio)
shows the previous layout (notebook as server) and should be updated after the migration.

## Server: what runs in k3s

| Stack (`kubernetes/apps/…`) | Deployments | Profile |
|---|---|---|
| `network` | pihole, tailscale-subnet-router | core |
| `dashboard` | homepage | core |
| `lakehouse` | minio (ns `data-ops`), metastore-db | core |
| `lakehouse` | spark-master, spark-worker-local, jupyter-lakehouse | dev |
| `devtools` | vscode-server, cloudbeaver | dev |
| `media` | jellyfin, qbittorrent, sonarr, prowlarr, unpackerr | media |
| `games` | minecraft, factorio, terraria\*, zomboid\* | games |

\* `homelab/autostart: "false"`: `mode games` leaves them off; use `homelabctl start <name>`.

### How config flows

```
config/homelab.env ─┐
                    ├─ homelabctl render ─► kustomize build ─► envsubst ─► kubectl apply
kubernetes/apps/* ──┘
kubernetes/secrets/secrets.yaml ─ homelabctl secrets ─► kubectl apply  (git-ignored)
```

Manifests use `${HOMELAB_SERVER_IP}`, `${HOMELAB_DATA_DIR}`, `${HOMELAB_LAN_CIDR}`,
`${HOMELAB_REPO_DIR}` and `${HOMELAB_TZ}`. Only those names are substituted, so
Spark's own `${env:...}` placeholders in `spark-config.yaml` are left alone.

### Data layout on the server

```
${HOMELAB_DATA_DIR}/
├── network/pihole/{etc-pihole,etc-dnsmasq.d}
├── media/{library,jellyfin/{config,cache},qbittorrent/config,sonarr,prowlarr}
├── games/{minecraft,terraria,zomboid,factorio}
├── lakehouse/{minio,postgres}
└── devtools/{cloudbeaver,vscode}
```

The `spark-pvc` volume (Jupyter notebooks) uses k3s' `local-path` provisioner,
under `/var/lib/rancher/k3s/storage/`.

## Phones

Ansible roles, run from any machine that can SSH to the phones (port 8022):

| Role | What it does |
|---|---|
| `termux_base` | `pkg update`, base packages, optional mirror fix |
| `phone_monitor` | Glances behind Nginx on `:8080/monitor/`, Termux:Boot autostart + wake lock |
| `spark_worker_termux` | Downloads Spark 3.5.0, starts/stops a worker against `spark://<server>:30077` |
| `termux_data_tools` | Optional (`--tags data-tools`): pandas, scrapy and friends |

## Known limitations (fixed in later phases)

- Everything is exposed through `LoadBalancer` ports / `hostNetwork`; two services
  share port 8080 (Spark UI and qBittorrent), so qBittorrent uses NodePort 30803.
  Phase 2 puts Traefik in front with names like `jellyfin.home.lan`.
- All apps live in the `default` namespace (MinIO in `data-ops`). Phase 2 moves to one namespace per stack.
- Images use `:latest`. Phase 2 pins versions (with Renovate to bump them).
- Secrets are a git-ignored file. Phase 2 moves them to SOPS + age so they can be committed encrypted.
