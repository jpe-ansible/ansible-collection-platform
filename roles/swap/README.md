# swap

## Purpose

Configure compressed RAM swap with systemd-zram-generator. The role activates zram and verifies it in `/proc/swaps`. Size changes take effect at the next boot.
Manage swappiness with `jacobpevans.platform.kernel_tuning`.

**Setting `swap_legacy_zvol_name` authorizes permanent deletion of that volume and its snapshots.**
Leave it empty to keep all disk swap. Supply only a dedicated swap volume, never a device path.
The role verifies the volume and its swap signature, swaps it off if active, removes the exact legacy fstab entry
and checks the active devices again before destruction. A missing volume needs no further device changes.

Check mode previews configuration and fstab changes and runs read-only probes. It cannot prove that zram will start or that retirement will succeed.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `swap_zram_size` | `"ram / 4"` | Generator size expression in MiB. |
| `swap_zram_compression_algorithm` | `zstd` | Compression algorithm. |
| `swap_zram_priority` | `100` | Swap priority. |
| `swap_legacy_zvol_name` | `""` | ZFS volume name to retire, including the pool prefix. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.swap
```
