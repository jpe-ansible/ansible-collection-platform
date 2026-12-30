# sanoid

## Purpose

Supply a dataset map keyed by ZFS path. Each value selects a template with `use_template` and can enable recursion.
Matching guest disks use the shorter guest policy unless assigned scratch. Scratch disables snapshots and pruning.
Replica retention discovers active cluster replication jobs before evaluating the caller's Syncoid targets.
Declare the permitted pools, optional additional target roots, default class and replica templates.
Additional roots allow targets below a literal path and default to none. A job can override the class with
`sanoid_replica_class`.
Only recursive jobs receive recursive retention. Review the rendered policy before enabling automatic pruning.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `sanoid_enabled` | `true` | Manage Sanoid. |
| `sanoid_package` | `sanoid` | Distribution package. |
| `sanoid_timer_enabled` | `true` | Enable or stop the Sanoid timer. |
| `sanoid_timer_randomized_delay_sec` | `90` | Randomized timer delay. |
| `sanoid_config_dir` | `/etc/sanoid` | Configuration directory. |
| `sanoid_templates` | `see defaults` | Snapshot counts and autosnap and autoprune settings by template. |
| `sanoid_datasets` | `{}` | Dataset assignments. |
| `sanoid_rpool_guest_dataset_pattern` | `'^rpool/data/(vm\|subvol)-[0-9]+-disk-[0-9]+$'` | Guest disk dataset pattern. |
| `sanoid_rpool_guest_template_name` | `rpool_guest` | Shorter retention policy for guest disks. |
| `sanoid_rpool_guest_monthly` | `0` | Monthly snapshots to retain for guest disks. |
| `sanoid_replica_retention_enabled` | `false` | Apply policies to replication targets. |
| `sanoid_replica_pools` | `[]` | Permitted pools when replica retention is enabled. |
| `sanoid_replica_additional_roots` | `[]` | Additional literal roots for permitted replica targets. |
| `sanoid_replica_default_class` | `""` | Class to use when a job omits one. |
| `sanoid_replica_templates` | `{}` | Policies keyed by replica_ and class name. |
| `sanoid_replica_datasets` | `{}` | Initial replica assignments. |
| `apps_storage_datasets_from_apps` | `caller` | Application declarations with snapshot_template. |
| `apps_storage_sanoid_datasets_from_apps` | `caller` | Additional application assignments. |
| `syncoid_enabled` | `caller` | Enable discovery in the Syncoid role. |
| `syncoid_jobs` | `caller` | Jobs providing target, options and optional class. |
| `syncoid_default_options` | `caller` | Default job flags for recursion detection. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.sanoid
      sanoid_datasets: "{{ snapshot_assignments }}"
```
