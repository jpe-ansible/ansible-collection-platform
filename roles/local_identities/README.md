# local_identities

## Purpose

Supply the names of enabled administrative accounts. Built-in accounts receive unrestricted sudo.
An enabled account with an empty sudo list loses its managed sudoers grant. Disabled accounts are left alone.
Only the primary account receives a static key. Without a key or a CA principal the role reports the missing login path.

Backup ingress replaces the authorized keys exclusively and takes recursive ownership of the selected directory.
The optional SQLite key must force sqlite3_rsync to a database exactly one directory below that root.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `local_identities_enabled` | `true` | Manage accounts. |
| `local_identities_jevans_enabled` | `true` | Manage the primary account. |
| `local_identities_jevans_user` | `""` | Primary login. Required when enabled. |
| `local_identities_jevans_shell` | `/bin/bash` | Primary shell. |
| `local_identities_jevans_ssh_public_key` | `derived` | Optional primary key from VM_SSH_PUBLIC_KEY. |
| `local_identities_admin_enabled` | `true` | Manage the certificate-only admin account. |
| `local_identities_admin_user` | `""` | Admin login. Required when enabled. |
| `local_identities_admin_shell` | `/bin/bash` | Admin shell. |
| `local_identities_host_admin_enabled` | `false` | Manage a separate host administrator. |
| `local_identities_host_admin_user` | `derived` | Host administrator login. |
| `host_admin_user` | `caller` | Fallback login for the host administrator. |
| `local_identities_host_admin_shell` | `/bin/bash` | Host administrator shell. |
| `local_identities_sudoers_dir` | `/etc/sudoers.d` | Directory for validated sudoers entries. |
| `local_identities_builtin_accounts` | `see defaults` | Administrative account definitions. |
| `local_identities_extra_accounts` | `[]` | Additional accounts with user, shell, enabled and sudo fields. |
| `local_identities_accounts` | `derived` | Combined account list. |
| `local_identities_readonly_diagnostics_sudo` | `see defaults` | Restricted diagnostic commands. |
| `local_identities_backup_ingress_enabled` | `false` | Manage backup ingress. |
| `local_identities_backup_ingress_user` | `backup-ingress` | Ingress login. |
| `local_identities_backup_ingress_shell` | `/bin/bash` | Ingress shell. |
| `local_identities_backup_ingress_ssh_public_key` | `""` | Required ingress key when enabled. |
| `local_identities_backup_ingress_dir` | `""` | Optional dedicated ingress directory. |
| `local_identities_backup_ingress_sqlite_rsync_ssh_public_key` | `""` | Optional restricted replica key. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.local_identities
      local_identities_jevans_user: "{{ primary_login }}"
      local_identities_admin_user: "{{ admin_login }}"
```
