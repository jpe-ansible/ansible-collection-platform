# ansible-collection-platform

Ansible collection for base platform services. Galaxy name: `jpe_ansible.platform`.

## Roles

| Role | Purpose |
| --- | --- |
| `jpe_ansible.platform.docker_engine` | >- |
| `jpe_ansible.platform.postgres` | >- |
| `jpe_ansible.platform.restic_backup` | >- |
| `jpe_ansible.platform.object_storage` | Deploy RustFS S3-compatible object storage |
| `jpe_ansible.platform.proxmox_backup_server` | Install Proxmox Backup Server on Debian and declare a datastore |
| `jpe_ansible.platform.traefik` | >- |
| `jpe_ansible.platform.haproxy` | Deploy HAProxy load balancer |
| `jpe_ansible.platform.keepalived` | Float the ingress VRRP virtual IP across the Traefik instances for automatic failover |
| `jpe_ansible.platform.technitium_dns` | Configure Technitium DNS server with internal zone and A records |
| `jpe_ansible.platform.technitium_install` | technitium install |
| `jpe_ansible.platform.ntp` | ntp |
| `jpe_ansible.platform.ssh_ca_trust` | ssh ca trust |
| `jpe_ansible.platform.systemd_restart_policy` | systemd restart policy |
| `jpe_ansible.platform.apt_recovery` | apt recovery |
| `jpe_ansible.platform.windows_baseline` | windows baseline |
| `jpe_ansible.platform.vdi_local_routes` | vdi local routes |
| `jpe_ansible.platform.workstation_connections` | workstation connections |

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
    - role: jpe_ansible.platform.docker_engine
```

## Licence

Apache-2.0. See [LICENSE](LICENSE).
