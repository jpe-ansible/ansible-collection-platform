# ansible-collection-platform

[![CI][ci-badge]][ci-link]
[![Release][release-badge]][release-link]
[![License][license-badge]][license-link]

Ansible collection for base platform services. Galaxy name: `jacobpevans.platform`.

## Supported systems

| Role | Purpose | Systems |
| --- | --- | --- |
| [docker_engine](roles/docker_engine/README.md) | Install Docker and its Compose plugin | not declared |
| [log_policy](roles/log_policy/README.md) | Bound journald storage and configure application log rotation | not declared |
| [data_disk](roles/data_disk/README.md) | Safely format and mount a dedicated data disk with systemd mount dependencies | not declared |
| [host_guard](roles/host_guard/README.md) | Require configured data paths to use separate non-root filesystems | not declared |
| [postgres](roles/postgres/README.md) | Run PostgreSQL and manage its backups | Debian 12, Debian 13 |
| [restic_backup](roles/restic_backup/README.md) | Schedule encrypted service backups with restic | Debian 12, Debian 13 |
| [sqlite_backup](roles/sqlite_backup/README.md) | Schedule consistent backups of live SQLite databases beside the originals | Debian 12, Debian 13 |
| [object_storage](roles/object_storage/README.md) | Deploy RustFS S3-compatible object storage | Debian 12, Debian 13 |
| [proxmox_backup_server](roles/proxmox_backup_server/README.md) | Install Proxmox Backup Server on Debian and declare a datastore | Debian 12, Debian 13 |
| [traefik](roles/traefik/README.md) | Configure reverse proxy and TLS ingress | Debian 12, Debian 13 |
| [haproxy](roles/haproxy/README.md) | Deploy HAProxy load balancer | Debian 12 |
| [keepalived](roles/keepalived/README.md) | Manage ingress VRRP failover | Debian 12, Debian 13, Ubuntu 22.04, Ubuntu 24.04 |
| [squid](roles/squid/README.md) | Forward proxy that allows each client group its own destinations | Debian 12, Debian 13 |
| [technitium_dns](roles/technitium_dns/README.md) | Configure DNS zones and records | Debian 12, Debian 13, Ubuntu 22.04, Ubuntu 24.04 |
| [technitium_install](roles/technitium_install/README.md) | Install Technitium DNS | not declared |
| [ulimits](roles/ulimits/README.md) | Set PAM and systemd resource limits | Debian stable |
| [pve_host_systemd_units](roles/pve_host_systemd_units/README.md) | Validate and install supplied systemd services | not declared |
| [common](roles/common/README.md) | Configure Debian packages, service policies, UTC and DNS | not declared |
| [swap](roles/swap/README.md) | Configure zram and optionally retire a named ZFS swap volume | not declared |
| [kernel_tuning](roles/kernel_tuning/README.md) | Manage sysctls, boot parameters and CPU policy | Debian stable |
| [crash_diagnostics](roles/crash_diagnostics/README.md) | Configure crash reporting and hardware checks | Debian 12, Debian 13 |
| [ntp](roles/ntp/README.md) | Synchronize the system clock with chrony | not declared |
| [nixos_deploy](roles/nixos_deploy/README.md) | Run a NixOS rebuild from the controller with caller-supplied inputs | not declared |
| [ssh_ca_trust](roles/ssh_ca_trust/README.md) | Distribute pinned SSH trust and validate guest access | Debian stable |
| [systemd_restart_policy](roles/systemd_restart_policy/README.md) | Configure systemd restart policies | not declared |
| [apt_recovery](roles/apt_recovery/README.md) | Recover interrupted apt operations | not declared |
| [apt_pinned_package](roles/apt_pinned_package/README.md) | Install a package at its declared version | not declared |
| [apt_backports](roles/apt_backports/README.md) | Prefer backports for selected source packages | Debian stable |
| [guest_upgrade](roles/guest_upgrade/README.md) | Upgrade Debian packages and check that the guest still serves | Debian 12, Debian 13 |
| [windows_baseline](roles/windows_baseline/README.md) | Configure Windows baseline settings | not declared |
| [vdi_local_routes](roles/vdi_local_routes/README.md) | Configure local VDI routes | not declared |
| [workstation_connections](roles/workstation_connections/README.md) | Configure workstation connections | not declared |
| [local_identities](roles/local_identities/README.md) | Manage local accounts and sudo access | Debian 12 |
| [nas_storage](roles/nas_storage/README.md) | Configure Samba shares and managed accounts | Debian stable |
| [postgres_standby](roles/postgres_standby/README.md) | Mirror PostgreSQL dumps to a standby archive | Debian 12 |
| [pve_mssql_dump_retention](roles/pve_mssql_dump_retention/README.md) | Verify SQL Server dump archives before pruning | Debian 12 |
| [sanoid](roles/sanoid/README.md) | Manage ZFS snapshot policies and replica retention | Debian 12 |
| [sqlite_standby](roles/sqlite_standby/README.md) | Append SQLite records to a standby archive | Debian 12 |
| [syncoid](roles/syncoid/README.md) | Schedule Syncoid replication and verify read-only restores | Debian 12 |
| [wol_enable](roles/wol_enable/README.md) | Persist Wake-on-LAN settings | Debian stable |
| [zfs_scrub_window](roles/zfs_scrub_window/README.md) | Schedule ZFS scrub pause and resume windows | Debian 12 |

Systems are those that the role metadata declares or a Molecule scenario runs.

The `common` and `proxmox_backup_server` roles require x86_64; `docker_engine` selects amd64 or arm64 packages; `postgres` downloads x86_64 or arm64 assets;
`object_storage` defaults to x86_64 and `traefik` to amd64 binaries.

## Install

```yaml
collections:
  - name: https://github.com/jpe-ansible/ansible-collection-platform.git
    type: git
    version: v0
```

Or build and install from a checkout:

```sh
ansible-galaxy collection build
ansible-galaxy collection install ./jacobpevans-platform-*.tar.gz
```

## Tested with

- ansible-core 2.21
- ansible-core 2.22

## Usage

```yaml
- hosts: all
  roles:
    - role: jacobpevans.platform.docker_engine
```

### Guest baseline

`jacobpevans.platform.baseline` is a playbook: package caches, time, metrics, log forwarding and
restart policies for every managed Linux guest. A repository imports it after
its inventory loader and names its own guests:

```yaml
- name: Configure the baseline of our guests
  ansible.builtin.import_playbook: jacobpevans.platform.baseline
  vars:
    baseline_hosts: haproxy_group
```

It reads `tofu_data` from localhost and the variables of its roles from the
importer's `group_vars`, for example `systemd_restart_policy_services`. Each
part has its own tag. The importer also installs
`jacobpevans.observability`, which holds three of the roles, and
`dryvist.homelab`, which holds the apt cache client. A host that is itself an
apt cache sets `baseline_apt_cache: false`. After the cache client, `apt_backports`
sets the Debian backports preference for `apt_backports_packages` (default `[git]`).
A host with `baseline_monitoring_only: true` gets only time, metrics and log
forwarding. It skips the package cache, backports preference, failure notice,
log and restart policies and Docker settings.

## Support and contributing

Report issues on [GitHub Issues](https://github.com/jpe-ansible/ansible-collection-platform/issues).
This collection follows the [Ansible Code of Conduct](https://docs.ansible.com/ansible/latest/community/code_of_conduct.html).
Releases follow semantic versioning; changes are recorded in [CHANGELOG.md](CHANGELOG.md).
See the [collection contributor guide](https://docs.ansible.com/projects/ansible/latest/community/collection_contributors/collection_requirements.html).

## License

Apache-2.0. See [LICENSE](LICENSE).

[ci-badge]: https://github.com/jpe-ansible/ansible-collection-platform/actions/workflows/ci-gate.yml/badge.svg?branch=main
[ci-link]: https://github.com/jpe-ansible/ansible-collection-platform/actions/workflows/ci-gate.yml?query=branch%3Amain
[release-badge]: https://img.shields.io/github/v/release/jpe-ansible/ansible-collection-platform?sort=semver
[release-link]: https://github.com/jpe-ansible/ansible-collection-platform/releases
[license-badge]: https://img.shields.io/github/license/jpe-ansible/ansible-collection-platform
[license-link]: LICENSE
