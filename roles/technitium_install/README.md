# technitium_install

## Purpose

Install or upgrade Technitium DNS on Debian-based hosts using a pinned
application archive and the configured internal mirror, then verify the server
API is healthy.

## Variables

See [defaults/main.yml](defaults/main.yml) for the complete variable set and defaults. Common options include:

| Variable | Default | Purpose |
| --- | --- | --- |
| `technitium_install_admin_password` | `TECHNITIUM_DNS_ADMIN_PASSWORD` | Admin password supplied through the environment. |
| `technitium_install_admin_user` | `admin` | Admin account name. |
| `technitium_install_port` | `5380` | Server API port. |
| `technitium_install_api_timeout` | `30` | API request timeout in seconds. |
| `technitium_install_app_version` | `15.6.2` | Pinned Technitium application version. |
| `technitium_install_mirror_endpoint` | role default | Internal mirror used to fetch the pinned archive. |
| `technitium_install_app_dir` | `/opt/technitium` | Application installation directory. |
| `technitium_install_data_dir` | `/etc/dns` | Server data directory. |

## Example

```yaml
- hosts: technitium_dns_group
  become: true
  roles:
    - jacobpevans.platform.technitium_install
```
