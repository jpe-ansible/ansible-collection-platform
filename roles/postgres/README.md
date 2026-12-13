# postgres

## Purpose

Install and configure PostgreSQL from the PGDG packages, with optional
streaming replication, pg_dump backups, pgBackRest S3 backups, and Patroni/etcd
high availability.

## Variables

The full variable set and defaults are split across [defaults/main](defaults/main/). Key options include:

| Variable | Default | Purpose |
| --- | --- | --- |
| `postgres_version` | `""` | Optional PostgreSQL major-version pin; empty follows the PGDG stable package. |
| `postgres_managed_databases` | `[]` | Databases managed by the role. |
| `postgres_primary_host` | `""` | Set to a host name to enable streaming replication. |
| `postgres_backup_enabled` | `true` | Enable scheduled logical backups. |
| `postgres_pgbackrest_enabled` | `true` | Enable S3-backed pgBackRest backups and WAL archiving. |
| `postgres_ha_manager` | `native` | Use native replication or opt into Patroni/etcd. |

## Example

```yaml
- hosts: postgres_group
  become: true
  roles:
    - jacobpevans.platform.postgres
```
