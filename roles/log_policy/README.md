# log_policy

## Purpose

Bound system journal storage and install logrotate rules for application logs.
The role leaves distribution logrotate configuration untouched.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `log_policy_journald_enabled` | `false` | Install the limits below, which delete older journal entries. `false` changes nothing on the host. |
| `log_policy_journald_system_max_use` | `1G` | Maximum space used by the system journal. |
| `log_policy_journald_system_keep_free` | `2G` | Space kept free for other data on the journal filesystem. |
| `log_policy_journald_max_retention_sec` | `30day` | Maximum journal entry age. |
| `log_policy_app_logs` | `[]` | Application logrotate stanzas, each with `paths`, `rotate`, and `size`. |

Each application entry accepts a list of paths or globs, a rotation count, and
a maximum file size. For example:

```yaml
log_policy_app_logs:
  - paths:
      - /var/log/example/*.log
    rotate: 7
    size: 100M
```

## Usage

```yaml
- hosts: linux_hosts
  become: true
  roles:
    - jacobpevans.platform.log_policy
```
