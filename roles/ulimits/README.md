# ulimits

## Purpose

Set file descriptor and process limits for PAM and systemd. Changes affect new sessions and newly started services.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ulimits_nofile` | `65536` | Soft and hard file descriptor limit. |
| `ulimits_nproc` | `65536` | Soft and hard process limit. |
| `ulimits_users` | `["*", root]` | PAM domains, including any caller-selected service accounts. |
| `ulimits_limits_file` | `/etc/security/limits.d/90-ansible.conf` | PAM limits file. |
| `ulimits_systemd_file` | `/etc/systemd/system.conf.d/limits.conf` | System manager drop-in. |
| `ulimits_skip_systemd_reload` | `false` | Suppress the reload where systemd is unavailable. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.ulimits
      vars:
        ulimits_nofile: 131072
```
