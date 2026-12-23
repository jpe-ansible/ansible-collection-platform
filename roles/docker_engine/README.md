# docker_engine

## Purpose

Install Docker CE and the Compose plugin on Debian or Ubuntu. The role checks
required LXC features and can optionally manage a Python virtual environment
for `community.docker` SDK modules.

## Variables

See [defaults/main.yml](defaults/main.yml) for the complete variable set and defaults. Common options include:

| Variable | Default | Purpose |
| --- | --- | --- |
| `docker_engine_manage_venv` | `false` | Install the Docker Python SDK and any extra packages in `/opt/ansible-venv`. |
| `docker_engine_set_global_interpreter` | `false` | Use that virtual environment for later tasks on the host. |
| `docker_engine_install_fuse_overlayfs` | `true` | Install the storage driver needed by Docker on ZFS-backed LXC guests. |
| `docker_engine_configure_daemon_json` | `false` | Apply this role's daemon settings. |
| `docker_engine_storage_driver` | `fuse-overlayfs` | Storage driver used when daemon storage settings are applied. |
| `docker_engine_registry` | the container tagged `registry` in `tofu_data`, or empty | Registry mirror as `host:port`; `package_cache_registry` overrides it. |
| `docker_engine_dns_opts` | `[]` | Optional resolver options for containers. |
| `docker_engine_proxy_url` | `""` | HTTP proxy the daemon uses for registry pulls; empty means direct. |
| `docker_engine_data_root` | unset | Optional data directory; sets daemon.json and the Docker mount dependency. |
| `docker_engine_data_root_migrated` | `false` | Allow changing an existing non-empty Docker data root after manually migrating its data. |
| `docker_engine_venv_extra_packages` | `[]` | Additional Python packages installed in the managed environment. |

## Usage

```yaml
- hosts: docker_hosts
  become: true
  roles:
    - jacobpevans.platform.docker_engine
```
