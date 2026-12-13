# apt_recovery

## Purpose

Wait for apt and dpkg locks, finish interrupted package configuration, and repair remaining broken dependencies without removing packages.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `apt_recovery_lock_retries` | `36` | Number of lock checks. |
| `apt_recovery_lock_delay` | `5` | Seconds between lock checks. |
| `apt_recovery_lock_paths` | dpkg and apt lock files | Lock files that must be clear before repair. |

## Example

```yaml
- hosts: debian_hosts
  become: true
  roles:
    - jacobpevans.platform.apt_recovery
```
