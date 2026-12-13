# vdi_local_routes

## Purpose

Persist Windows routes for selected internal subnets through the guest's LAN gateway so VPN default routes do not break management traffic.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `vdi_local_routes_destinations` | `vdi_preserved_cidrs` or `[]` | Destination CIDRs to keep on the LAN. |
| `vdi_local_routes_gateway` | `vdi_gateway` or empty | LAN gateway for those routes. |
| `vdi_local_routes_metric` | `1` | Metric assigned to each route. |

The role fails when destinations or a gateway are missing.

## Example

```yaml
- hosts: vdi_group
  roles:
    - jacobpevans.platform.vdi_local_routes
```
