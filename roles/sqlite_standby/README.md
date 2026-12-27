# sqlite_standby

## Purpose

The source needs sqlite3 and SSH access from the standby. Each job takes an online backup and pulls it with rsync.
The first copy seeds the archive. Subsequent runs append rows above the maximum key for each table and retain existing rows.
Use monotonic keys. A job failure is reported after the remaining jobs run. The timer starts only with jobs configured.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `sqlite_standby_enabled` | `true` | Manage the standby. |
| `sqlite_standby_packages` | `see defaults` | Packages to install on the standby. |
| `sqlite_standby_log_dir` | `/var/log/sqlite-standby` | Directory for daily logs. |
| `sqlite_standby_on_calendar` | `"*-*-* 03:30:00"` | Timer calendar expression. |
| `sqlite_standby_persistent` | `true` | Catch up missed timer runs. |
| `sqlite_standby_healthcheck_url` | `""` | Optional success and failure ping URL. |
| `sqlite_standby_run_now` | `false` | Run immediately after setup when jobs exist. |
| `sqlite_standby_jobs` | `[]` | Sources and local archive destinations. |
| `sqlite_standby_staging_dir` | `/var/lib/sqlite-standby` | Temporary snapshot directory. |
| `sqlite_standby_sqlite_bin` | `sqlite3` | SQLite executable on both endpoints. |
| `sqlite_standby_randomized_delay_sec` | `1800` | Fixed timer jitter in seconds. |

Each job supplies `name`, `source_host`, `source_path`, `archive_path` and a nonempty list of `tables` with `name` and `key` fields.

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.sqlite_standby
      sqlite_standby_jobs: "{{ archive_jobs }}"
```
