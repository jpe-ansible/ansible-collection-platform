# technitium_dns

## Purpose

Configure Technitium DNS zones, records, forwarders, ingress aliases, and optional HA zone transfers and health-checked apex records.

## Variables

The complete variable set and defaults are split across [defaults/main](defaults/main/). Common inputs include:

| Variable | Default | Purpose |
| --- | --- | --- |
| `technitium_dns_api_url` | derived from host and port | Technitium API endpoint. |
| `technitium_dns_admin_user` | `admin` | API account name. |
| `technitium_dns_admin_password` | `TECHNITIUM_DNS_ADMIN_PASSWORD` | API password from the environment. |
| `technitium_dns_zone` | `PROXMOX_SUBDOMAIN` | Authoritative child zone. |
| `technitium_dns_guests` | every guest in `tofu_data` | Guests whose names the zone publishes. |
| `technitium_dns_a_records` | `[]` | Explicit A records. |
| `technitium_dns_cname_records` | role defaults | Service CNAME aliases. |
| `technitium_dns_forwarders` | role defaults | Upstream resolver endpoints. |
| `technitium_dns_apex_health_check_enabled` | `true` | Enable the apex health-check timer. |

## Usage

```yaml
- hosts: technitium_dns_group
  become: true
  roles:
    - jacobpevans.platform.technitium_dns
```

The role writes only records whose type, TTL or value differs from the live zone. A dry run lists the names a real run writes and
the live names that nothing declares; the role never deletes the latter.
