# zfs_scrub_window

## Purpose

The services pause active scrubs and resume paused scrubs. The distribution still initiates scrubs.
Timers never catch up missed events. Enabling the role requires at least one named pool.
Removing a pool retires its timers and services. Disabling removes all managed units and the throttle configuration.
The module parameters take effect at boot and on configuration changes.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `zfs_scrub_window_enabled` | `false` | Manage the window and throttle. |
| `zfs_scrub_window_pools` | `[]` | Pool names for both timers. |
| `zfs_scrub_window_resume_oncalendar` | `"*-*-* 04:00:00 UTC"` | Resume schedule. |
| `zfs_scrub_window_pause_oncalendar` | `"*-*-* 10:00:00 UTC"` | Pause schedule. |
| `zfs_scrub_window_randomized_delay_sec` | `1800` | Fixed timer jitter in seconds. |
| `zfs_scrub_window_module_params` | `see defaults` | Module parameters and values for systemd-tmpfiles. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.zfs_scrub_window
      zfs_scrub_window_enabled: true
      zfs_scrub_window_pools: [tank]
```
