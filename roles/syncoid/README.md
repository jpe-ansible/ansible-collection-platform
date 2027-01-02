# syncoid

## Purpose

The role reads cluster replication jobs before evaluating the pull list. A failed discovery stops the run.
A job supplies `name`, `source`, `target`, optional `options` and a `schedule` group. Each group locks independently.
Cron schedules only populated groups. The boot service can trigger a completion unit on both success and failure.
Use a trusted account and supply only trusted command options.

**Retirement is destructive.** Declare the exact pool and literal paths under its `replica/` subtree, or below `syncoid_retired_dataset_roots`.
Dataset removal includes snapshots and refuses children. Snapshot removal never recurses or accepts autosnap or `__base__` names.
Abort only explicitly named receives with a saved token. Missing objects are ignored, unexpected lookup errors stop the run.
Check mode reads state without aborting or destroying.
When `syncoid_replica_root` is set, the role reads the datasets below it. It fails on a leaf that no job, retirement entry
or keep entry covers. A dataset below the target of a recursive job counts as covered, even when its source is gone.

The restore check clones the latest snapshot read-only, verifies a nonempty bucket directory and cleans up on exit.
Reserve the dataset name ending in `-restore-check` next to the source. A stale clone there is destroyed before a new test.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `syncoid_enabled` | `true` | Manage replication. |
| `syncoid_package` | `sanoid` | Package providing Syncoid. |
| `syncoid_user` | `root` | Replication cron account. Its primary group can read the wrapper. |
| `syncoid_log_dir` | `/var/log/syncoid` | Daily log and lock directory. |
| `syncoid_cron_hour` | `2` | Default group hour. |
| `syncoid_cron_minute` | `17` | Default group minute. |
| `syncoid_extra_schedules` | `{}` | Additional groups with hour and minute. |
| `syncoid_healthcheck_url` | `""` | Optional fallback ping URL. |
| `syncoid_healthcheck_urls` | `{}` | Per-group ping URLs. |
| `syncoid_run_now` | `false` | Start each configured group now. |
| `syncoid_trigger` | `cron` | Use cron or boot. |
| `syncoid_boot_timeout` | `"2h"` | Boot service runtime cap. |
| `syncoid_boot_poweroff_on_complete` | `false` | Trigger the completion unit after success or failure. |
| `syncoid_boot_oncomplete_unit` | `node-auto-poweroff.service` | Completion service. |
| `syncoid_default_options` | `"--recursive --no-sync-snap --quiet"` | Options for jobs without overrides. |
| `syncoid_jobs` | `[]` | Replication jobs. |
| `syncoid_restore_check_enabled` | `false` | Schedule the read-only restore exercise. |
| `syncoid_restore_check_dataset` | `""` | Source dataset for the disposable clone. |
| `syncoid_restore_check_bucket` | `""` | Required bucket directory name. |
| `syncoid_restore_check_search_depth` | `5` | Maximum directory search depth. |
| `syncoid_restore_check_on_calendar` | `"Sat *-*-* 05:52:00"` | Restore timer schedule. |
| `syncoid_restore_check_randomized_delay_sec` | `"1h"` | Fixed restore timer jitter. |
| `syncoid_restore_check_timeout` | `"30min"` | Restore service runtime cap. |
| `syncoid_restore_check_tmp_dir` | `/run` | Base for temporary clone mounts. |
| `syncoid_restore_check_logger` | `logger` | Syslog command. |
| `syncoid_restore_check_wants` | `derived` | Effective restore scheduling condition. |
| `syncoid_replica_pool` | `""` | Required pool for retirement and receive cleanup. |
| `syncoid_replica_root` | `""` | Replica root to check for undeclared datasets. |
| `syncoid_retired_replica_datasets` | `[]` | Exact replica leaves to destroy with snapshots. |
| `syncoid_retired_dataset_roots` | `["<pool>/replica"]` | Parents of datasets to retire. Every root must start with `<syncoid_replica_pool>/`. |
| `syncoid_kept_replica_datasets` | `[]` | Replica datasets to keep without a job, including descendants. |
| `syncoid_retired_replica_snapshots` | `[]` | Exact non-autosnap snapshots to destroy. |
| `syncoid_aborted_replica_receives` | `[]` | Exact datasets whose saved receives should be aborted. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.syncoid
      syncoid_jobs: "{{ replication_jobs }}"
```
