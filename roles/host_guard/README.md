# host_guard

## Purpose

Check that required data paths are mounted separately from the root filesystem.
The role only reads mount facts and does not change the host.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `host_guard_required_mounts` | `[]` | Exact mount points that must use a device distinct from `/`. |

## Example

```yaml
- hosts: linux_hosts
  roles:
    - role: jacobpevans.platform.host_guard
      vars:
        host_guard_required_mounts:
          - /srv/data
```
