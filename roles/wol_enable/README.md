# wol_enable

## Purpose

Enable Wake-on-LAN in firmware first. The role checks the live interface and magic packet support,
sets the device with ethtool and persists the setting through udev. A supplied MAC follows interface renames.
For node publication the permanent address takes precedence over the runtime address.
Set `wol_enable_node_config` to false on systems without pvenode.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `wol_enable_enabled` | `false` | Configure Wake-on-LAN. |
| `wol_enable_interface` | `""` | Stable physical interface name. Required when enabled. |
| `wol_enable_mac` | `""` | Optional six-octet address for device selection and publication. |
| `wol_enable_node_config` | `true` | Publish the address with pvenode. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.wol_enable
      wol_enable_enabled: true
      wol_enable_interface: "{{ uplink_interface }}"
      wol_enable_node_config: false
```
