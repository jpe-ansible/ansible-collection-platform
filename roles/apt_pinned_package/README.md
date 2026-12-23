# apt_pinned_package

Install one apt package and keep it on its declared version, also through later upgrades of the distribution.

## Installation

The role is part of the collection `jacobpevans.platform`.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `apt_pinned_package_name` | `""` | Package to install; every caller sets it. |
| `apt_pinned_package_version` | `""` | Version pattern to stay on; empty means no limit. |
| `apt_pinned_package_default_release` | `""` | Suite to prefer; empty means the apt default. |

## Usage

```yaml
- hosts: debian_hosts
  become: true
  roles:
    - role: jacobpevans.platform.apt_pinned_package
      vars:
        apt_pinned_package_name: postgresql-18-pgvector
        apt_pinned_package_version: "0.8*"
```
