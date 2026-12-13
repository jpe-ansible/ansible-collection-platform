# windows_baseline

## Purpose

Apply the Windows guest baseline: wait briefly for WinRM, keep WinRM enabled at boot, set the computer name, and enable private networking and RDP access.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `windows_baseline_winrm_port` | `5985` | WinRM listener port checked by the role. |
| `windows_baseline_winrm_wait_timeout` | `60` | Wait timeout in seconds. |
| `windows_baseline_default_password` | inventory platform default or empty | Optional password target for the authenticated local administrator account. |

See [defaults/main.yml](defaults/main.yml) for descriptions and password behavior.

## Example

```yaml
- hosts: windows_hosts
  roles:
    - jacobpevans.platform.windows_baseline
```
