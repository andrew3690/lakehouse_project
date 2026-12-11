# Runbook: rotate the passwords that were committed

The repository is public. Before the restructure, these values were committed in
plain text and are still readable in the git history:

| What | Where it was | How to rotate |
|---|---|---|
| Pi-hole web password | `kubernets_files/pihole.yaml` | New value in `pihole-secrets.WEBPASSWORD`, then `homelabctl secrets && homelabctl apply network`. **If you use that password anywhere else, change it there too.** |
| qBittorrent web UI password | `kubernets_files/unpackerr.yaml`, `homepage_config/services.yaml` | Change it in the qBittorrent UI (Tools › Options › Web UI), then put it in `media-secrets` and `homepage-secrets`. |
| MinIO root password | `kubernets_files/minio-deployment.yaml`, `minio-k8s.yaml` | New value in `minio-credentials.MINIO_ROOT_PASSWORD` **and** `lakehouse-secrets.MINIO_SECRET_KEY`, then `homelabctl apply lakehouse`. If MinIO refuses to start with the new root password, start it with the old one and change it with `mc admin user` / a new access key. |
| Project Zomboid admin password | `kubernets_files/zomboid.yaml` | New value in `games-secrets`. The server may keep the old one in its saved config: change it in-game with `/setpassword` or in `Server/*.ini`. |

Also check:
- The Postgres password **only applies the first time** the database is created. To change it:
  `kubectl exec -it deploy/metastore-db -- psql -U postgres -c "ALTER USER postgres PASSWORD '<new>';"`
  then update `lakehouse-secrets`.
- Tailscale auth key: it was never committed, but if it's reusable, prefer an ephemeral/one-off key.

## Optional: remove them from history

Rotating is what actually protects you. Removing them from history only reduces exposure,
and forks/clones made before that keep the old data. If you also want a clean history:

1. Make the repo private in GitHub settings (simplest), **or**
2. Rewrite history with `git filter-repo --replace-text` and force-push `main`
   (everyone with a clone must re-clone).
