# nas_storage

## Purpose

Provision the backing datasets first. The role requires real directories before setting ownership and masks.
It manages all share snippets in the Samba include directory. Supply an explicit empty list to remove them.
A missing declaration stops reconciliation. The default protocol floor is SMB3. Guest mapping is disabled.

Each share needs a unique name and absolute path. Optional fields include `valid_users`, `force_group`, `comment`,
`read_only`, `browsable`, `create_mask`, `directory_mask`, `time_machine` and `time_machine_max_size`.
Each managed user needs a unique `secret_prefix` and can specify `unix_groups`, `shell` and `create_home`.
Supply a non-root service username and password by prefix and suffix or configure a KV v2 read.
Only password changes trigger rotation. Set a share's `browsable` flag to false to hide it from listings.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `nas_storage_config` | `derived` | Share configuration derived from the caller. |
| `nas_storage_from_tofu` | `caller` | Optional group_name, workgroup, min_protocol, macos_optimized, shares and managed_users. |
| `nas_storage_group_name` | `derived` | Default Unix group. |
| `nas_storage_smb_workgroup` | `derived` | Samba workgroup. |
| `nas_storage_smb_min_protocol` | `derived` | Minimum protocol. |
| `nas_storage_macos_optimized` | `derived` | Enable macOS extensions. |
| `nas_storage_packages` | `see defaults` | Packages to install. |
| `nas_storage_password_fingerprint_dir` | `"/etc/samba/password-fingerprints"` | Root-only password fingerprint directory. |
| `nas_storage_smb_validate_cmd` | `'sh -c "testparm -s \"%s\" 2>/dev/null"'` | Validate candidate files with testparm. |
| `nas_storage_managed_users` | `derived` | Samba service accounts. |
| `nas_storage_shares` | `derived` | Complete share list. |
| `nas_storage_bao_addr` | `derived` | Optional OpenBao base URL. |
| `nas_storage_bao_token` | `derived` | Token for the optional read. |
| `nas_storage_bao_path` | `""` | Caller-selected KV v2 API path under v1. |
| `nas_storage_username_field_suffix` | `_username` | Username field suffix. |
| `nas_storage_password_field_suffix` | `_password` | Password field suffix. |
| `nas_storage_secrets` | `{}` | Resolved usernames and passwords. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.nas_storage
      nas_storage_shares: "{{ storage_shares }}"
      nas_storage_managed_users: "{{ share_accounts }}"
      nas_storage_secrets: "{{ share_credentials }}"
```
