# squid

Installs a small forward proxy that allows each group of clients its own
destinations and refuses everything else. Use it as the only way out for guests
whose firewall lets them reach nothing but this proxy: a firewall rule can't tell
one hostname from another, and this role can.

## Usage

```yaml
- hosts: squid_group
  become: true
  roles:
    - role: jacobpevans.platform.squid
      vars:
        squid_egress_profiles:
          builders:
            group: builder_group
            domains: [deb.debian.org, .example.com]
```

## Egress profiles

`squid_egress_profiles` maps a profile name to its clients and what they may reach.

| Field | Meaning |
| --- | --- |
| `group` | Inventory group whose members are the clients |
| `hosts` | List of clients, used instead of `group` |
| `domains` | Allowed hostnames; a leading dot also allows every subdomain |
| `denied_destinations` | Address ranges to refuse; every other address is allowed, and `domains` is ignored |
| `per_host` | `true` gives each client its own allowlist and refuses it everything else |
| `domains_by_host` | With `per_host`: hostname lists by client, added to `domains` |
| `parent` | Another proxy, as `address:port`, that every request of these clients leaves through |

Rules that follow from this:

- **Clients match by MAC address**, from `container_mac` in each client's inventory
  variables. The proxy and its clients must share one layer-2 segment, and the guest
  firewall must keep a guest from changing its MAC.
- **A client without `container_mac` stops the run.** An empty value leaves the client
  out, and the final `http_access deny all` refuses it.
- **Per-host profiles come first.** Each of their clients is refused everything else
  before a shared profile can allow it more. Allowlists are never merged across clients.
- **Hostnames compare as written** (`dstdomain -n`). The proxy doesn't open TLS, so it
  doesn't check that the other end of a tunnel really is that host.
- **`denied_destinations`** suits a client that must read any public page. The proxy
  resolves the name and refuses the request if an address is in the list.
  `squid_non_public_destinations` holds every range that isn't public.
- **`parent`** suits clients that must leave through a VPN. While the parent is down their
  requests fail; this proxy never sends them out itself.

Adding a hostname widens what the clients can send out as well as what they can fetch.
Treat it like a new firewall rule.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `squid_egress_profiles` | none, required | Clients and their destinations |
| `squid_port` | `tofu_data.constants.service_ports.squid_proxy` | Listen port |
| `squid_safe_ports`, `squid_ssl_ports` | 80 and 443, 443 | Ports a client may ask for; CONNECT only reaches the second list |
| `squid_non_public_destinations` | every non-public range | Ready list for `denied_destinations` |
| `squid_config_path` | `/etc/squid/squid.conf` | Where the config goes |

The proxy keeps no disk cache, removes the client's address from outgoing requests,
and asks for no login.

## Verification

Squid's own parser checks the config before it is installed, and the previous file
stays beside it as a backup. From a client:

```bash
# allowed
curl -sS -o /dev/null -w '%{http_code}\n' -x "$https_proxy" https://deb.debian.org/
# refused: expect 403 from the proxy
curl -sS -o /dev/null -w '%{http_code}\n' -x "$https_proxy" https://example.net/
```

`/var/log/squid/access.log` on the proxy lists each refusal as `TCP_DENIED`.
