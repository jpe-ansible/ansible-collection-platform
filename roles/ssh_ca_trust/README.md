# ssh_ca_trust

## Purpose

Install a pinned SSH CA and per-login principal files. Optionally issue host certificates on the controller,
validate container SSH settings and update eligible Debian VMs through the guest agent.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ssh_ca_trust_rollout_enabled` | `false` | Permit rollout when a CA fingerprint is pinned. |
| `ssh_ca_trust_enabled` | `derived` | Activation gate derived from the pin and rollout switch. |
| `ssh_ca_trust_bao_addr` | `""` | OpenBao endpoint. |
| `ssh_ca_trust_node_ssh_private_key_file` | `""` | Optional private key for the connection to guests through their node. |
| `ssh_ca_trust_recovery_home` | `/root` | Home directory whose `authorized_keys` must hold a static recovery key. |
| `ssh_ca_trust_mount` | `""` | Caller-supplied SSH CA mount. |
| `ssh_ca_trust_ca_fingerprint` | `""` | Expected SSH public key fingerprint. |
| `ssh_ca_trust_extra_ca_keys` | `[]` | Additional CA public keys for rotation. |
| `ssh_ca_trust_principals` | `{}` | Map each local login to the list of principals authorized to use it. |
| `ssh_ca_trust_allow_users` | `[]` | Logins of the AllowUsers directive; an empty list sets no directive. Outside containers it must name `ansible_user`. |
| `ssh_ca_trust_manage_lxc` | `true` | Push trust into running local containers. |
| `ssh_ca_trust_lxc_exec_timeout` | `60` | Positive timeout in seconds for each container operation. |
| `ssh_ca_trust_lxc_principals` | `{}` | Login map required for container management. |
| `ssh_ca_trust_manage_vms` | `true` | Push trust to running SSH-managed Debian VMs with a responsive guest agent. |
| `ssh_ca_trust_require_all_vms` | `false` | Fail after the push when a running SSH-managed VM did not qualify for it. |
| `ssh_ca_trust_vm_principals` | `{}` | Login map required for VM management. |
| `ssh_ca_trust_lxc_allow_users_extra` | `[]` | Extra logins permitted by the container AllowUsers directive. |
| `ssh_ca_trust_host_admin_user` | `""` | Dedicated login required for container principal grants and revocation. |
| `ssh_ca_trust_host_admin_principals` | `[]` | Principals granted the dedicated login on tagged guests. |
| `ssh_ca_trust_host_admin_guest_tags` | `[]` | Inventory tags selecting guests for the dedicated login. |
| `ssh_ca_trust_host_admin_guest_vmids` | `[]` | Container IDs selected from the inventory. |
| `ssh_ca_trust_lxc_ready` | `{}` | Per-container readiness updated after the SSH configuration check. |
| `ssh_ca_trust_lxc_nixos` | `{}` | Container OS flags from node configuration. |
| `ssh_ca_trust_ca_file` | `/etc/ssh/trusted-user-ca-keys.pem` | Path of the trusted CA key file. |
| `ssh_ca_trust_principals_dir` | `/etc/ssh/principals` | Directory containing per-login principal files. |
| `ssh_ca_trust_dropin` | `/etc/ssh/sshd_config.d/99-openbao-ca.conf` | SSH server configuration fragment. |
| `ssh_ca_trust_kex_preferred` | `see defaults` | Ordered key exchange algorithms filtered against local OpenSSH support. |
| `ssh_ca_trust_kex_enabled` | `true` | Manage the effective SSH key exchange list. |
| `ssh_ca_trust_fingerprint_files` | `derived` | Files compared before and after a container update. |
| `ssh_ca_trust_lxc_fingerprint_files_nixos` | `derived` | NixOS comparison paths excluding the configuration fragment. |
| `ssh_ca_trust_host_cert_enabled` | `false` | Issue and renew SSH host certificates. |
| `ssh_ca_trust_host_cert_role` | `""` | Caller-supplied signing role when issuing certificates. |
| `ssh_ca_trust_host_cert_renew_before` | `45d` | Renew when fewer than this many days remain. |
| `ssh_ca_trust_host_cert_now` | `derived` | Local timestamp used to evaluate certificate expiry. |
| `ssh_ca_trust_host_cert_path` | `/etc/ssh/ssh_host_ed25519_key-cert.pub` | Installed host certificate file. |
| `ssh_ca_trust_host_cert_domain` | `""` | Caller-provided domain for host certificate principals. |
| `ssh_ca_trust_host_cert_fqdn` | `derived` | Host certificate principal derived from inventory name and domain. |
| `ssh_ca_trust_host_cert_bao_token` | `""` | Controller token for signing. |
| `containers_from_tofu` | `caller` | Guest records with node, ansible_pct_vmid, fqdn and tags. |
| `vms_from_tofu` | `caller` | VM records with node, vmid and ansible_connection. |
| `proxmox_node_name` | `caller` | Name used for guest selection, defaulting to the inventory name. |
| `ansible_host` | `caller` | Connection target for tagged containers. |
| `ansible_user` | `caller` | Connection login used for the direct guest recovery key check. |

Set the mount, address, fingerprint and login maps before enabling rollout. For a directly managed guest,
disable both guest-management switches. Keep a static recovery key for root on a node or for the login on a
direct guest. A container needs none, because its node can always enter it. The role requires a synchronized
clock and at least one supported classical key exchange when managing the key exchange list.

Container management removes the dedicated administrative principals file from unselected guests.
Set the dedicated login explicitly and keep it separate from the container login map. Tagged containers use
the optional `ssh_ca_trust_node_ssh_private_key_file`. VM files are staged and rolled back on validation
failure. Host signing also needs an explicit role, domain and controller token.

## Usage

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.ssh_ca_trust
      ssh_ca_trust_rollout_enabled: false
      ssh_ca_trust_manage_lxc: false
      ssh_ca_trust_manage_vms: false
      ssh_ca_trust_principals:
        deploy: [automation]
```

A container without a reachable SSH server is managed through its node:

```yaml
- hosts: containers
  vars:
    ansible_connection: community.proxmox.proxmox_pct_remote
    ansible_user: root
  roles:
    - role: jacobpevans.platform.ssh_ca_trust
      ssh_ca_trust_manage_lxc: false
      ssh_ca_trust_manage_vms: false
      ssh_ca_trust_principals:
        root: [automation]
      ssh_ca_trust_allow_users: [root]
```

In such a container the role installs a missing SSH server and starts it only after the configuration is checked.
On NixOS it writes the trust files, but never the SSH server configuration: it reports one that does not use them.
There the play also has to put `/run/current-system/sw/bin` into `PATH`.
