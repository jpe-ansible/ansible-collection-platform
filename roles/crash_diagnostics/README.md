# crash_diagnostics

## Purpose

Configure crash diagnostics, hardware monitoring and boot-time memory tests.
The role installs diagnostic packages, applies kernel settings and checks the persistent sysctl file.
On physical hosts it enables disk and hardware error monitoring and routes systemd-pstore dumps to the journal.
GRUB changes take effect after reboot. Review the panic policy and obsolete file list before use.

## Boot partitions

On legacy BIOS systems managed by proxmox-boot-tool, the role resolves every listed boot UUID, reports stale entries
and installs memtest86+ on each available EFI system partition. It mounts each partition temporarily without updating fstab.
Cleanup unmounts the partition even after a failed copy. Check mode leaves the boot files untouched.
UEFI skips the BIOS menu installation. All systems clean up the legacy mount entry without deleting nonempty directories.

The standalone play `jacobpevans.platform.crash_diagnostics` takes the target group in `baseline_hosts`.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `crash_diagnostics_packages` | Package list in defaults | Packages for crash capture, tracing, disk checks and memory testing. |
| `crash_diagnostics_smartd_conf` | `/etc/smartd.conf` | Disk monitoring configuration. |
| `crash_diagnostics_smartd_directives` | DEVICESCAN rule in defaults | Device discovery, schedules, temperature and raw sector counters. |
| `crash_diagnostics_smartd_udev_rule` | `/etc/udev/rules.d/60-smartd-rescan.rules` | Disk hotplug rescan rule. |
| `crash_diagnostics_sysctl_settings` | Panic, watchdog and logging settings | Kernel settings with name, value and optional comment. |
| `crash_diagnostics_hung_task_timeout_secs` | `120` | Seconds before a blocked task counts as hung. |
| `crash_diagnostics_panic_on_oom` | `0` | Kernel panic policy on memory exhaustion. |
| `crash_diagnostics_grub_dropin` | `/etc/default/grub.d/99-crash-diagnostics.cfg` | GRUB configuration fragment. |
| `crash_diagnostics_grub_params` | Watchdog, panic, error reporting and power settings | Arguments appended at boot. |
| `crash_diagnostics_sysctl_file` | `/etc/sysctl.d/60-crash-diagnostics.conf` | File read by systemd at boot. |
| `crash_diagnostics_sysctl_cleanup` | Legacy paths in defaults | Obsolete sysctl files to remove. |
| `crash_diagnostics_memory_log_dir` | `/var/log/memory-config` | Directory for memory reports. |
| `crash_diagnostics_memory_log_retention` | `30` | Boot reports to retain. |
| `crash_diagnostics_memory_logger_script` | `/usr/local/bin/memory-config-logger.sh` | Boot report executable. |
| `crash_diagnostics_mce_log_file` | `/var/log/mce-monitor.log` | Machine check event log. |
| `crash_diagnostics_mce_monitor_script` | `/usr/local/bin/mce-monitor.sh` | Machine check monitor executable. |
| `crash_diagnostics_pstore_conf_dropin` | `/etc/pstore.conf.d/10-journal.conf` | Journal storage policy for panic dumps. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.crash_diagnostics
      vars:
        crash_diagnostics_hung_task_timeout_secs: 120
```
