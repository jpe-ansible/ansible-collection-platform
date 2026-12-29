# nixos_deploy

## Purpose

Run `nixos-rebuild` from the controller with a caller-selected flake
configuration and SSH target.

## Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `nixos_deploy_flake_ref` | required | Pinned flake reference containing the configuration. |
| `nixos_deploy_host_attr` | required | Attribute under `nixosConfigurations`. |
| `nixos_deploy_target` | required | SSH target that receives the built closure. |
| `nixos_deploy_action` | `switch` | One of `switch`, `boot`, `test`, or `dry-activate`. |
| `nixos_deploy_extra_args` | `[]` | Additional `nixos-rebuild` arguments. |
| `nixos_deploy_ssh_options` | key of the guest and Ansible's own `ssh_common_args` | Options for the SSH connections of `nixos-rebuild`; empty passes none. |
| `nixos_deploy_timeout` | `840` | Command timeout in seconds. |

## Example

```yaml
- hosts: all
  roles:
    - role: jacobpevans.platform.nixos_deploy
      vars:
        nixos_deploy_flake_ref: "<pinned flake reference>"
        nixos_deploy_host_attr: "<configuration attribute>"
        nixos_deploy_target: "<SSH target>"
```

## License

Apache-2.0.
