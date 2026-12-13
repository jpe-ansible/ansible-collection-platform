# workstation_connections

## Purpose

Validate and publish the inventory-derived workstation connection profile to the configured OpenBao KV v2 document.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `workstation_connections_profile` | `tofu_data.workstation_connections.proxman` | Profile to validate and publish. |
| `workstation_connections_addr` | `BAO_ADDR` or empty | OpenBao API address from the environment. |
| `workstation_connections_token` | `BAO_TOKEN` or empty | OpenBao token from the environment. |

The token must have read and create or update capabilities for the target
document. Keep credentials in the environment or secret manager; do not put
them in playbook variables.

## Example

```yaml
- hosts: localhost
  connection: local
  roles:
    - jacobpevans.platform.workstation_connections
```
