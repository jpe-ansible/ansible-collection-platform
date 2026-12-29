# sqlite_backup

Schedules consistent backups of live SQLite databases, for apps that have no scheduled database backup of their own.

Each database is copied with SQLite's online backup command and gets its final name, with a UTC timestamp, only after
`PRAGMA integrity_check` returned `ok`. The copy lies in `.backups` beneath the configured directory, under the
database's own relative path. A database that cannot be copied or checked makes the job fail and keeps all its older
copies; otherwise those older than the retention time are removed. The role does not send the copies anywhere: put the
directory on storage that is snapshotted or replicated.

## Usage

```yaml
- hosts: app_servers
  become: true
  roles:
    - role: jacobpevans.platform.sqlite_backup
      vars:
        sqlite_backup_dirs:
          - /var/lib/example
```

The role scans each directory and one level below it for `*.db`, `*.sqlite` and `*.sqlite3`. A configured directory without a
database makes the job fail, so a wrong path does not look like a good backup. The role runs the job once in each
converge for the same reason.

All variables and their defaults are in [`defaults/main.yml`](defaults/main.yml).

## Reports

Set `sqlite_backup_healthcheck_url`, or `sqlite_backup_gatus_url` or `sqlite_backup_kuma_url` with
`sqlite_backup_gatus_token`, to report each run. Without them, only the exit code of the service shows a failure.

## Retirement

With an empty `sqlite_backup_dirs` the role removes the timer, the service and the script. Existing copies stay.
