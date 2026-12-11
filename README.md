# 🏠 Homelab

> A self-hosted homelab built from a PC, a few old Android phones (running without
> their lithium batteries) and an old notebook driving a telemetry-free TV.
> It hosts DNS/ad-blocking, a VPN, storage, media, game servers, and a hybrid
> x86 + ARM **Spark/Delta Lake** cluster.

![k3s](https://img.shields.io/badge/k3s-single%20node-blue) ![Ansible](https://img.shields.io/badge/Ansible-phones%20%2B%20server-red) ![Spark](https://img.shields.io/badge/Apache%20Spark-3.5.0-orange) ![Nodes](https://img.shields.io/badge/Nodes-x86%20%2B%20ARM64-green)

## Machines

| Machine | Role | Managed by |
|---|---|---|
| **New PC** | 24/7 server: k3s, storage, VPN, DNS, media, games, Spark master | Ansible (`server`) + Kubernetes |
| **Old notebook** | Linux box behind the TV (Kodi / Moonlight). TV itself stays offline | Ansible (`tvbox`), Phase 7 |
| **Android phones** (no battery, Termux) | Spark workers, per-phone monitoring | Ansible (`phones`) |

Details: [docs/architecture.md](docs/architecture.md) · Hardware notes: [docs/hardware.md](docs/hardware.md) · Plan: [docs/roadmap.md](docs/roadmap.md)

## Repository layout

```
├── ansible/            # Inventory (all IPs live here), playbooks, roles
│   ├── inventory/      #   hosts.yml + group_vars
│   ├── playbooks/      #   server.yml, phones.yml, spark-workers.yml, site.yml
│   └── roles/          #   k3s_server, termux_base, phone_monitor, spark_worker_termux, termux_data_tools
├── kubernetes/         # Everything that runs in k3s, one folder per stack (Kustomize)
│   ├── apps/           #   network, dashboard, media, games, lakehouse, devtools
│   └── secrets/        #   secrets.example.yaml (copy -> secrets.yaml, git-ignored)
├── lakehouse/          # Spark image, notebooks, Python requirements, local workspace
├── config/             # homelab.env.example (copy -> homelab.env, git-ignored)
├── scripts/homelabctl  # One CLI for apply / modes / workers / images
└── docs/               # Architecture, hardware, roadmap, runbooks, diagrams
```

## Quick start (on the server)

```bash
cp config/homelab.env.example config/homelab.env              # server IP, data dir, timezone
cp kubernetes/secrets/secrets.example.yaml kubernetes/secrets/secrets.yaml   # fill every CHANGE_ME
cd ansible && ansible-playbook playbooks/server.yml -K && cd ..   # k3s + tools
scripts/homelabctl images      # build + import the lakehouse Spark image
scripts/homelabctl secrets     # create the Kubernetes Secrets
scripts/homelabctl apply       # deploy every stack
```

Phones: install Termux (+ Termux:Boot), `pkg install openssh python`, run `sshd`,
add your SSH key, then `cd ansible && ansible-playbook playbooks/phones.yml`.

## Daily use

```bash
scripts/homelabctl status              # what's running, by profile
scripts/homelabctl mode dev            # Spark/Jupyter/VS Code on (+ phone workers), media & games off
scripts/homelabctl mode media games    # media + games on, dev off (phone workers stopped)
scripts/homelabctl mode all
scripts/homelabctl start zomboid       # heavy game servers are opt-in
scripts/homelabctl apply media         # re-deploy one stack after editing it
```

Every Deployment has a `homelab/profile` label: `core` (DNS, VPN, dashboard,
storage, metastore) is always on; `dev`, `media` and `games` are switched by `mode`.

## Services

| Service | URL / port | Profile |
|---|---|---|
| Homepage dashboard | `http://<server>/` | core |
| Pi-hole | `<server>:53`, `http://<server>:8081/admin` | core |
| Tailscale subnet router | your tailnet | core |
| MinIO (S3) | `:9000`, console `:9001` | core |
| Metastore (Postgres) | `:5432` | core |
| Jellyfin · Sonarr · Prowlarr | `:8096` · `:8989` · `:9696` | media |
| qBittorrent | `:30803` (torrent `6881`) | media |
| Minecraft · Factorio | `:25565` · `:34197/udp` | games |
| Terraria · Project Zomboid (opt-in) | `:7777` · `:16261-16262/udp` | games |
| Spark master | UI `:30080`, cluster `:30077` | dev |
| JupyterLab · VS Code · CloudBeaver | `:8888` · `:8443` · `:8978` | dev |
| Phone monitor (Glances) | `http://<phone>:8080/monitor/` | — |

## Security

This repository is **public**. Passwords never go in manifests: they live in
`kubernetes/secrets/secrets.yaml` (git-ignored) and CI fails if a manifest gets a
literal password. Passwords that were committed before the restructure are in the
git history and must be considered leaked: see
[docs/runbooks/rotate-exposed-secrets.md](docs/runbooks/rotate-exposed-secrets.md).

## License

[MIT](LICENSE)
