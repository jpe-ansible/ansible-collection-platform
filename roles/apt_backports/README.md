# apt_backports

On a released Debian, prefer the guest's own backports suite for every binary
of the guest's architecture that is built from a listed source package. At
priority 500 the newer version wins against stable. Other backports keep
priority 100. The role installs and upgrades nothing.
`guest_upgrade` refreshes the package lists and runs `unattended-upgrade` with
`origin=*` to upgrade installed packages.

## Installation

The role is part of the collection `jacobpevans.platform`.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `apt_backports_packages` | `[git]` | Debian source package names. Set `[]` to remove the preference and leave the shared sources file alone. |

## Which packages belong in the list

Choose programs the guest serves or uses for its work when stable is too old
for that work and backports carries a suitable version. Never include the
kernel, ZFS, the C library, systemd, OpenSSH or a widely shared library.
The Debian security team covers stable. Security updates for a backport
depend on its maintainer.

## Usage

The guest baseline runs `jacobpevans.platform.apt_backports` after the apt cache
client. A guest group's inventory replaces the default list, so repeat `git`
when adding source names to `apt_backports_packages`.
