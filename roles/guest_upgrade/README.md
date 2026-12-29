# guest_upgrade

Upgrade the packages of a Debian guest and check that it still serves.

`unattended-upgrades` does the upgrade and `needrestart` restarts the services
that run replaced files. The role adds what they do not do: it refreshes the
package lists, starts the upgrade at the time of the job instead of the daily
timer, and compares failed units, listening TCP ports and running containers
before and after.

Every configured package source counts. A changed settings file stays as it is.
To keep a package on its version, pin it, for example with
[apt_pinned_package](../apt_pinned_package/README.md).

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `guest_upgrade_timeout` | `10m` | Time after which the upgrade stops between two package steps. |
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

A check run with `--diff` lists the upgrades that the current package lists offer.

## When a guest fails

The run is red and names the failed package step or what the guest no longer
serves. The role takes no snapshot. Go back to the latest snapshot or backup of
the guest that the virtualization host holds.
