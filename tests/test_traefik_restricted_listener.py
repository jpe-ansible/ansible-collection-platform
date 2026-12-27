"""Restricted Traefik listeners stay isolated to one entry point."""

from pathlib import Path
import re

import yaml
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/traefik"
ENV = Environment(loader=FileSystemLoader(ROLE / "templates"), keep_trailing_newline=True)
ENV.filters["bool"] = lambda value: str(value).lower() in {"1", "true", "yes", "on"}
ENV.filters["regex_replace"] = lambda value, pattern, replacement: re.sub(pattern, replacement, str(value))
LISTENER = {
    "name": "sample-hook", "port": 8445, "method": "POST", "path": "/hooks/example",
    "client_ranges": ["192.0.2.0/24", "198.51.100.0/24"], "backend_url": "http://192.0.2.20:8080",
}
ROUTES = [
    {"name": name, "fqdn": f"{name}.example.test", "servers": [f"http://192.0.2.{ip}:8080"],
     "failover_fallback": False}
    for ip, name in ((10, "ordinary-one"), (11, "ordinary-two"))
]
STATIC = {
    "traefik_metrics_enabled": False, "traefik_public_ingress": None,
    "traefik_dashboard_enabled": False, "traefik_dashboard_breakglass_enabled": False,
    "traefik_acme_email": "", "traefik_acme_ca_server": "https://acme.example.test/directory",
    "traefik_acme_storage": "/tmp/acme.json", "traefik_acme_dns_resolvers": [],
    "traefik_acme_disable_propagation_check": True, "traefik_acme_delay_before_checks": "60s",
    "traefik_backend_dial_timeout": "10s", "traefik_backend_response_header_timeout": "120s",
    "traefik_dynamic_dir": "/tmp/dynamic", "traefik_tracing_enabled": False,
}
DYNAMIC = {
    "traefik_routes": ROUTES, "traefik_openbao_oauth_callback_enabled": False,
    "traefik_base_domain": "example.test", "traefik_wall_kiosk_networks": [],
    "traefik_wall_kiosk_route_names": [], "traefik_public_ingress": None,
    "traefik_dashboard_enabled": False, "traefik_backend_dial_timeout": "10s",
    "traefik_backend_response_header_timeout": "120s", "traefik_backend_read_idle_timeout": "30s",
    "traefik_tls_min_version": "VersionTLS12", "traefik_tls_curve_preferences": ["X25519"],
    "traefik_tls_sni_strict": False,
}


def _render(template, values):
    return yaml.safe_load(ENV.get_template(template).render(**values))


def _static(listeners):
    return _render("traefik.yml.j2", dict(STATIC, traefik_restricted_listeners=listeners))


def _dynamic(listeners):
    return _render("dynamic.yml.j2", dict(DYNAMIC, traefik_restricted_listeners=listeners))


def test_empty_default_adds_no_restricted_entrypoint_router_or_service():
    static, dynamic = _static([]), _dynamic([])["http"]
    assert not any(name.startswith("restricted-") for name in static["entryPoints"])
    assert not any(name.startswith("restricted-") for name in dynamic["routers"])
    assert not any(name.startswith("restricted-") for name in dynamic["services"])


def test_listener_is_the_only_router_on_its_entrypoint_and_matches_its_contract():
    static, dynamic = _static([LISTENER]), _dynamic([LISTENER])["http"]
    entrypoint = "restricted-sample-hook"
    assert static["entryPoints"][entrypoint]["address"] == ":8445"
    routers = dynamic["routers"]
    attached = [router for router in routers.values() if entrypoint in router["entryPoints"]]
    assert len(attached) == 1
    router = attached[0]
    assert router["entryPoints"] == [entrypoint]
    assert router["rule"] == (
        "Method(`POST`) && Path(`/hooks/example`) && "
        "(ClientIP(`192.0.2.0/24`) || ClientIP(`198.51.100.0/24`))"
    )
    for name, ordinary in routers.items():
        assert ordinary["entryPoints"]
        if name != "restricted-sample-hook":
            assert entrypoint not in ordinary["entryPoints"]
    assert dynamic["services"]["restricted-sample-hook"]["loadBalancer"] == {
        "passHostHeader": False, "servers": [{"url": LISTENER["backend_url"]}],
    }


def test_role_assertion_rejects_an_empty_client_range_list():
    tasks = yaml.safe_load((ROLE / "tasks/main.yml").read_text(encoding="utf-8"))
    task = next(task for task in tasks if task.get("name") == "Require non-empty client ranges for restricted listeners")
    condition = ENV.compile_expression(task["ansible.builtin.assert"]["that"])
    assert condition(item={"client_ranges": []}) is False
    assert condition(item={"client_ranges": ["192.0.2.0/24"]}) is True
