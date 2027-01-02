# guest_upgrade

Upgrade the packages of a Debian guest and check that it still serves.

`apt` does the upgrade and `needrestart` restarts the services that run replaced
files. The role also refreshes the package lists, switches the daily timer of
`unattended-upgrades` off, and compares failed units (not timers whose file is gone), listening TCP ports and
running containers before and after. An upgrade that would remove a package
fails. The upgrade runs detached: when the job is cut, the packages still finish.

Every configured package source counts. A changed settings file stays as it is.
To keep a package on its version, pin it, for example with
[apt_pinned_package](../apt_pinned_package/README.md).

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `guest_upgrade_reboot` | `false` | Restart the guest when an upgraded package asks for it. Otherwise the run reports it. |
| `guest_upgrade_health_timeout` | `180` | Seconds the guest has to serve again what it served before. |

## Usage

Go through the guests one at a time, so that a failed guest stops the run before
the next one starts:

```yaml
- hosts: debian_guests
  become: true
  gather_facts: false
  serial: 1
  roles:
    - jacobpevans.platform.guest_upgrade
```

A check run refreshes the package lists too, and with `--diff` it lists the
upgrades of the real run.

## When a guest fails

The run is red and names the failed package step or what the guest no longer
serves. The role takes no snapshot. Go back to the latest snapshot or backup of
the guest that the virtualization host holds.
