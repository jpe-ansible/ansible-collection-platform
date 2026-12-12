# ansible-collection-platform

Ansible collection for base platform services. Galaxy name: `jacobpevans.platform`.

## Roles

| Role | Purpose |
| --- | --- |
| `jacobpevans.platform.docker_engine` | >- |
| `jacobpevans.platform.postgres` | >- |
| `jacobpevans.platform.restic_backup` | >- |
| `jacobpevans.platform.object_storage` | Deploy RustFS S3-compatible object storage |
| `jacobpevans.platform.proxmox_backup_server` | Install Proxmox Backup Server on Debian and declare a datastore |
| `jacobpevans.platform.traefik` | >- |
| `jacobpevans.platform.haproxy` | Deploy HAProxy load balancer |
| `jacobpevans.platform.keepalived` | Float the ingress VRRP virtual IP across the Traefik instances for automatic failover |
| `jacobpevans.platform.technitium_dns` | Configure Technitium DNS server with internal zone and A records |
| `jacobpevans.platform.technitium_install` | technitium install |
| `jacobpevans.platform.ntp` | ntp |
| `jacobpevans.platform.ssh_ca_trust` | ssh ca trust |
| `jacobpevans.platform.systemd_restart_policy` | systemd restart policy |
| `jacobpevans.platform.apt_recovery` | apt recovery |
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

## Use

```yaml
- hosts: all
  roles:
    - role: jacobpevans.platform.docker_engine
```

## Licence

Apache-2.0. See [LICENSE](LICENSE).
