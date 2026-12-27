# pve_mssql_dump_retention

## Purpose

Disabled by default. Supply absolute, distinct source and archive directories and the expected ZFS pool.
The archive parent must be mounted from that pool. A mount over the archive directory is refused.
Preview candidates first. Set `pve_mssql_dump_retention_dry_run` to false to authorize removal of verified source directories.

Only dated SQL Server dump directories qualify. The newest margin, strict age cutoff and batch limit all apply.
The role tests zstd integrity, compares tar contents and requires unique, complete members before removing a source.
A previously created archive must pass the same checks. The target needs findmnt, GNU tar and zstd.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `pve_mssql_dump_retention_enabled` | `false` | Enable selection and reporting. |
| `pve_mssql_dump_retention_dry_run` | `true` | Report candidates without archiving or pruning. |
| `pve_mssql_dump_retention_age_days` | `30` | Minimum age in days. |
| `pve_mssql_dump_retention_keep_newest` | `5` | Number of newest dumps to protect regardless of age. |
| `pve_mssql_dump_retention_max_dirs_per_run` | `40` | Maximum directories per run. |
| `pve_mssql_dump_retention_source_dir` | `""` | Source directory. |
| `pve_mssql_dump_retention_archive_dir` | `""` | Destination under the mounted dataset. |
| `pve_mssql_dump_retention_archive_pool` | `""` | Expected pool name. Required when enabled. |
| `pve_mssql_dump_retention_mount_table` | `caller` | Optional trusted findmnt rows for isolated tests. Omit for live mount detection. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.pve_mssql_dump_retention
      pve_mssql_dump_retention_enabled: true
      pve_mssql_dump_retention_source_dir: "{{ dump_source }}"
      pve_mssql_dump_retention_archive_dir: "{{ dump_archive }}"
      pve_mssql_dump_retention_archive_pool: "{{ archive_pool }}"
```
