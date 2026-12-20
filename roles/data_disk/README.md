# data_disk

## Purpose

Format an explicitly approved, empty block device when needed, mount it through
`/etc/fstab`, and make selected systemd units wait for the mount. The role
refuses unstable kernel device names, existing partition tables, unexpected
filesystems, and mount points that already contain data on the root filesystem.
It does not migrate or remove existing files.

Formatting is disabled by default. Set `data_disk_allow_format: true` only
after verifying that the stable device selector identifies the intended empty
device. A matching existing filesystem can be mounted with formatting disabled.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `data_disk_device` | `""` | Stable selector such as `/dev/disk/by-id/...`. |
| `data_disk_filesystem` | `ext4` | Filesystem type to mount or create. |
| `data_disk_mount_point` | `""` | Absolute non-root mount point. |
| `data_disk_mount_options` | `[defaults]` | Additional fstab options; `nofail` and `x-systemd.device-timeout=30s` are added automatically. |
| `data_disk_allow_format` | `false` | Allow filesystem creation on an empty device. |
| `data_disk_owner` | `root` | Owner of the mounted filesystem root. |
| `data_disk_mode` | `0755` | Mode for the mounted filesystem root. |
| `data_disk_systemd_units` | `[]` | Units that receive a `RequiresMountsFor` drop-in. |

## Example

```yaml
- hosts: data_hosts
  become: true
  vars:
    data_disk_device: /dev/disk/by-id/example-data-disk
    data_disk_mount_point: /srv/data
    data_disk_allow_format: true
    data_disk_systemd_units:
      - docker.service
  roles:
    - jacobpevans.platform.data_disk
```
