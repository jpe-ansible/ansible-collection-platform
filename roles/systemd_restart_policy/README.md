# systemd_restart_policy

## Purpose

Install a systemd service drop-in that applies a consistent restart policy to a declared list of services.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `systemd_restart_policy_services` | `[]` | Service names whose `.service` units receive the override. |
| `systemd_restart_policy_restart` | `always` | `Restart` policy. |
| `systemd_restart_policy_restart_sec` | `1s` | Initial restart delay. |
| `systemd_restart_policy_restart_steps` | `5` | Number of backoff steps. |
| `systemd_restart_policy_restart_max_delay_sec` | `300s` | Maximum restart delay. |
| `systemd_restart_policy_start_limit_interval_sec` | `0` | Start-limit interval. |
| `systemd_restart_policy_start_limit_burst` | `100` | Start-limit burst. |

## Example

```yaml
- hosts: service_hosts
  become: true
  vars:
    systemd_restart_policy_services:
      - example-worker
  roles:
    - jacobpevans.platform.systemd_restart_policy
```
