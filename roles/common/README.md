# common

## Purpose

Configure Debian packages, UTC, service restarts and gateway DNS.
The role starts rasdaemon and lm-sensors and sets a five-second restart delay on failure for both services and Docker.
Keep those monitoring packages installed when overriding the package list.

The role replaces `/etc/resolv.conf` when it finds a default IPv4 gateway. Supply the search domain when the gathered domain is unsuitable.
To enable mail relay, set the relay flag, destination and port together.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `common_packages` | `[htop, iotop, lm-sensors, rasdaemon]` | Packages to install. |
| `common_dns_search_domain` | Gathered domain | Search domain for the resolver when an IPv4 gateway exists. |
| `common_postfix_relay_enabled` | `false` | Configure an existing Postfix installation. |
| `common_postfix_relay_host` | Required for relay | Relay destination without brackets. |
| `common_postfix_relay_port` | Required for relay | SMTP port on the relay. |
| `local_identities_backup_ingress_enabled` | `false` | Install sqlite3_rsync on Linux x86_64. |
| `common_sqlite_rsync_version` | `"3.54.1"` | SQLite tools version. |
| `common_sqlite_rsync_release_year` | `"2026"` | Archive release year. |
| `common_sqlite_rsync_sha256` | Pinned in defaults | SHA-256 digest of the downloaded archive. |
| `common_sqlite_rsync_archive_id` | Derived from version | Numeric archive identifier. |
| `common_sqlite_rsync_download_url` | Derived from year and archive ID | SQLite tools archive URL. |
| `common_sqlite_rsync_cache_dir` | `/var/cache/sqlite-rsync` | Directory for cached downloads. |
| `common_sqlite_rsync_archive_path` | Derived from cache and archive ID | Local zip archive path. |
| `common_sqlite_rsync_staging_dir` | Versioned directory under `/usr/local/lib` | Directory for extracting sqlite3_rsync. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.common
      vars:
        common_postfix_relay_enabled: false
```
