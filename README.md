# ansible-collection-platform

[![CI][ci-badge]][ci-link]
[![Release][release-badge]][release-link]
[![License][license-badge]][license-link]

Ansible collection for base platform services. Galaxy name: `jacobpevans.platform`.

## Roles

| Role | Purpose |
| --- | --- |
| `jacobpevans.platform.docker_engine` | >- |
| `jacobpevans.platform.log_policy` | Bound journald storage and configure application log rotation |
| `jacobpevans.platform.data_disk` | Safely format and mount a dedicated data disk with systemd mount dependencies |
| `jacobpevans.platform.host_guard` | Require configured data paths to use separate non-root filesystems |
| `jacobpevans.platform.postgres` | >- |
| `jacobpevans.platform.restic_backup` | >- |
| `jacobpevans.platform.sqlite_backup` | Schedule consistent backups of live SQLite databases beside the originals |
| `jacobpevans.platform.object_storage` | Deploy RustFS S3-compatible object storage |
| `jacobpevans.platform.proxmox_backup_server` | Install Proxmox Backup Server on Debian and declare a datastore |
| `jacobpevans.platform.traefik` | >- |
| `jacobpevans.platform.haproxy` | Deploy HAProxy load balancer |
| `jacobpevans.platform.keepalived` | Float the ingress VRRP virtual IP across the Traefik instances for automatic failover |
| `jacobpevans.platform.squid` | Forward proxy that allows each client group its own destinations |
| `jacobpevans.platform.technitium_dns` | Configure Technitium DNS server with internal zone and A records |
| `jacobpevans.platform.technitium_install` | technitium install |
| `jacobpevans.platform.ulimits` | Set PAM and systemd resource limits |
| `jacobpevans.platform.pve_host_systemd_units` | Validate and install supplied systemd services |
| `jacobpevans.platform.common` | Configure Debian packages, service policies, UTC and DNS |
| `jacobpevans.platform.swap` | Configure zram and optionally retire a named ZFS swap volume |
| `jacobpevans.platform.kernel_tuning` | Manage sysctls, boot parameters and CPU policy |
| `jacobpevans.platform.crash_diagnostics` | Configure crash reporting, hardware monitoring and memory tests |
| `jacobpevans.platform.ntp` | ntp |
| `jacobpevans.platform.nixos_deploy` | Run a NixOS rebuild from the controller with caller-supplied inputs |
| `jacobpevans.platform.ssh_ca_trust` | ssh ca trust |
| `jacobpevans.platform.systemd_restart_policy` | systemd restart policy |
| `jacobpevans.platform.apt_recovery` | apt recovery |
| `jacobpevans.platform.apt_pinned_package` | Install a package and keep it on its declared version |
| `jacobpevans.platform.windows_baseline` | windows baseline |
| `jacobpevans.platform.vdi_local_routes` | vdi local routes |
| `jacobpevans.platform.workstation_connections` | workstation connections |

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
apt cache sets `baseline_apt_cache: false`.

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
