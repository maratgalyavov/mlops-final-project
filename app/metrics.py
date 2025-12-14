from prometheus_client import Counter, Gauge, Histogram

api_requests_total = Counter("api_requests_total", "Total API requests", ["endpoint", "method"])
api_index_events_total = Counter("api_index_events_total", "Total ads published for indexing")
api_ads_total = Gauge("api_ads_total", "Total ads indexed")
api_search_latency_seconds = Histogram(
    "api_search_latency_seconds", "Latency for search endpoint in seconds"
)

