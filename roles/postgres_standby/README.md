# postgres_standby

## Purpose

The role creates a dedicated SSH key. Authorize its public key on each source before starting a pull.
The mirror uses rsync with deletion limited to matching dump files and preserves local ownership.
Use a dedicated archive directory. Removing all jobs stops and disables an existing timer.
Optional uploads send the newest dump per database to each target. Credentials stay in a root-only environment file.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `postgres_standby_enabled` | `true` | Manage the standby. |
| `postgres_standby_packages` | `see defaults` | Packages to install on the standby. |
| `postgres_standby_log_dir` | `/var/log/postgres-standby` | Directory for daily logs. |
| `postgres_standby_on_calendar` | `"*-*-* 06:50:00 UTC"` | Timer calendar expression. |
| `postgres_standby_persistent` | `true` | Catch up missed timer runs. |
| `postgres_standby_healthcheck_url` | `""` | Optional success and failure ping URL. |
| `postgres_standby_run_now` | `false` | Run immediately after setup when jobs exist. |
| `postgres_standby_jobs` | `[]` | Sources and local archive destinations. |
| `postgres_standby_ssh_key` | `/root/.ssh/id_postgres_standby` | Dedicated pull key path. |
| `postgres_standby_s3_targets` | `[]` | Optional upload destinations. |
| `postgres_standby_s3_env_file` | `/etc/postgres-standby-s3.env` | Root-only file for upload credentials. |

Each job supplies `name`, `source_host`, `source_dir` and `archive_dir`. A restricted remote root may use `/` for the source.
Each upload target supplies `name`, `bucket`, `access_key` and `secret_key`. Optional fields are `endpoint_url` and `prefix` (defaults to the job name).

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.postgres_standby
      postgres_standby_jobs: "{{ archive_jobs }}"
```
