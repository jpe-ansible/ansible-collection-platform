# ntp

## Purpose

Synchronize the system clock with chrony. The role validates a staged configuration before replacing the live file.
In a system container it stops, disables and masks chrony because the host owns the clock.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `ntp_servers` | `[]` | Explicit sources with options, without the `server` keyword. |
| `ntp_pools` | Four Debian pools | Pool directives without the `pool` keyword. Used when there are no explicit servers or fallback is enabled. |
| `ntp_fallback_pools` | `false` | Keep pools alongside explicit servers. |
| `ntp_prefer_gateway` | `false` | Add the default IPv4 gateway with `iburst prefer` when facts supply one. |
| `ntp_serve` | `false` | Serve time to the allowed networks. |
| `ntp_allow_cidrs` | `[]` | Client networks allowed in server mode. |
| `ntp_makestep_threshold` | `1.0` | Clock offset in seconds above which chrony can step the clock. |
| `ntp_makestep_limit` | `-1` | Updates eligible for stepping. A negative limit allows any update. |
| `ntp_rtcsync` | `true` | Write corrected time to the hardware clock. |
| `ntp_service_state` | `started` | Service state on hosts. |
| `ntp_service_enabled` | `true` | Enable the service at boot on hosts. |
| `ntp_config_file` | `/etc/chrony/chrony.conf` | Destination for the validated configuration. |

## Example

```yaml
- hosts: all
  become: true
  roles:
    - role: jacobpevans.platform.ntp
      vars:
        ntp_prefer_gateway: true
        ntp_fallback_pools: true
```

Gather network facts for gateway preference. If no gateway is available, chrony still uses the configured sources.
Check the selected sources with `chronyc sources -v` and clock offset with `chronyc tracking`.
