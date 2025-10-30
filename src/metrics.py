"""Metriche Prometheus per EasyMCP."""

from prometheus_client import Counter, Gauge, Histogram, generate_latest

# Definisci le metriche
specs_loaded_total = Counter(
    "easymcp_specs_loaded_total",
    "Numero totale di specifiche OpenAPI caricate",
    ["spec_name"],
)

specs_reload_total = Counter(
    "easymcp_specs_reload_total",
    "Numero totale di reload effettuati",
)

specs_errors_total = Counter(
    "easymcp_specs_errors_total",
    "Numero totale di errori nel caricamento specs",
    ["spec_name", "error_type"],
)

active_specs = Gauge(
    "easymcp_active_specs",
    "Numero di specifiche OpenAPI attive",
)

spec_load_duration_seconds = Histogram(
    "easymcp_spec_load_duration_seconds",
    "Tempo per caricare una specifica OpenAPI",
    ["spec_name"],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0),
)

api_requests_total = Counter(
    "easymcp_api_requests_total",
    "Numero totale di richieste API",
    ["spec_name", "method", "status_code"],
)

api_request_duration_seconds = Histogram(
    "easymcp_api_request_duration_seconds",
    "Durata delle richieste API",
    ["spec_name", "method"],
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 5.0, 10.0),
)


def generate_metrics() -> bytes:
    """Genera il payload delle metriche per Prometheus.

    Returns:
        Payload delle metriche in formato Prometheus
    """
    return generate_latest()
