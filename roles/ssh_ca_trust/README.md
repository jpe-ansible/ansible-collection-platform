# ssh_ca_trust

## Purpose

Optionally configure OpenSSH to trust a pinned OpenBao SSH user CA, install
per-user principals files, and validate the effective sshd configuration
before reloading it.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ssh_ca_trust_rollout_enabled` | `false` | Explicitly enable the rollout for a host group. |
| `ssh_ca_trust_ca_fingerprint` | environment value or empty | Expected CA fingerprint from `SSH_CA_FINGERPRINT`. |
| `ssh_ca_trust_enabled` | derived | Trust is enabled only when rollout is enabled and a fingerprint is set. |
| `ssh_ca_trust_extra_ca_keys` | `[]` | Additional trusted CA public keys. |
| `ssh_ca_trust_principals` | role defaults | Map of user names to allowed certificate principals. |
| `ssh_ca_trust_ca_file` | `/etc/ssh/trusted-user-ca-keys.pem` | Installed trusted CA keys file. |
| `ssh_ca_trust_principals_dir` | `/etc/ssh/principals` | Installed principals directory. |

See [defaults/main.yml](defaults/main.yml) for all paths and connection settings.

## Example

```yaml
- hosts: linux_hosts
  become: true
  roles:
    - jacobpevans.platform.ssh_ca_trust
```
