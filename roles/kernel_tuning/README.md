# kernel_tuning

## Purpose

Manage kernel modules, memory settings and optional boot parameters.
The sysctl file must sort after `10-pve.conf` for bridge filtering to take precedence.
The role removes the older `10-proxmox-tuning.conf` file.

Boot changes require Proxmox boot tooling. Legacy BIOS uses an additive GRUB drop-in. UEFI updates an existing
`/etc/kernel/cmdline` with a backup, preserving unmanaged options. Unknown boot modes and missing UEFI command lines leave boot settings alone.
Reboot to apply boot changes. Coordinate shared panic settings with `crash_diagnostics`.

Enable the C6 workaround only after confirming the processor supports the specified registers.
Turning it off disables the unit. The register change persists until reboot.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `kernel_tuning_hwmon_modules` | `[drivetemp]` | Hardware monitoring modules to load now and at boot. |
| `kernel_tuning_swappiness` | `10` | Value of vm.swappiness. |
| `kernel_tuning_vfs_cache_pressure` | `50` | Value of vm.vfs_cache_pressure. |
| `kernel_tuning_dirty_ratio` | `10` | Dirty page ratio for foreground writeback. |
| `kernel_tuning_dirty_background_ratio` | `5` | Dirty page ratio for background writeback. |
| `kernel_tuning_overcommit_memory` | `0` | Memory overcommit mode. |
| `kernel_tuning_bridge_filter` | `false` | Enable IPv4 and IPv6 filtering for bridged traffic. |
| `kernel_tuning_sysctl_file` | `/etc/sysctl.d/60-proxmox-tuning.conf` | Tuning file loaded after the distribution defaults. |
| `kernel_tuning_boot_params_enabled` | `false` | Manage boot arguments with proxmox-boot-tool. |
| `kernel_tuning_clocksource` | `""` | Optional clock source override. |
| `kernel_tuning_tsc_mode` | `""` | Optional timestamp counter mode. |
| `kernel_tuning_disable_smt` | `false` | Add nosmt at boot. |
| `kernel_tuning_disable_deep_cstates` | `false` | Set processor.max_cstate to one. |
| `kernel_tuning_nmi_watchdog` | `1` | Non-maskable interrupt watchdog setting. |
| `kernel_tuning_softlockup_panic` | `1` | Panic on soft lockup. |
| `kernel_tuning_hung_task_panic` | `1` | Panic on hung tasks. |
| `kernel_tuning_mce_level` | `3` | Machine check reporting level. |
| `kernel_tuning_edac_report` | `1` | Error detection and correction reporting. |
| `kernel_tuning_disable_zen_c6` | `false` | Install and verify the processor-specific C6 workaround. |
| `kernel_tuning_cpu_governor` | `""` | Frequency governor for all cores, empty removes the declaration. |
| `kernel_tuning_cpu_governor_file` | `/etc/tmpfiles.d/cpu-governor.conf` | Systemd tmpfiles declaration. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.kernel_tuning
      vars:
        kernel_tuning_swappiness: 20
```
