# pve_host_systemd_units

## Purpose

Validate and install caller-supplied systemd services. Supply trusted, secret-free unit text. The role writes root-owned files with mode `0644`.
It flushes pending handlers before managing service state. A package change restarts supplied services
that request packages and the started state.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `pve_host_systemd_units_contracts` | `[]` | Service definitions and optional Python dependencies. |

| Key | Required | Default | Purpose |
| --- | --- | --- | --- |
| `name` | yes | — | A systemd `.service` unit name |
| `content` | yes | — | Complete unit text with `[Unit]`, `[Service]`, and `ExecStart` |
| `state` | no | `stopped` | `started` or `stopped` |
| `enabled` | no | `false` | Whether the unit starts at boot |
| `python_virtualenv` | when packages are supplied | — | Existing absolute Python virtualenv used by the service |
| `python_packages` | no | `[]` | Python requirement strings installed into that virtualenv |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.pve_host_systemd_units
      vars:
        pve_host_systemd_units_contracts:
          - name: example.service
            content: |
              [Unit]
              Description=Example
              [Service]
              ExecStart=/usr/bin/true
```
