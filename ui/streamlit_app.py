import os
import time
import requests
import pandas as pd
import streamlit as st

API_URL = os.getenv("API_URL", "http://api:8000")


st.set_page_config(page_title="Semantic Search Demo", layout="wide")
st.title("Semantic Search for Classifieds")
st.caption("Async indexing via RabbitMQ + Qdrant + FastAPI + Streamlit")

tab_search, tab_add, tab_analytics = st.tabs(["Search", "Add Ad", "Analytics"])


def call_api(method: str, path: str, **kwargs):
    url = f"{API_URL}{path}"
    resp = requests.request(method, url, timeout=30, **kwargs)
    resp.raise_for_status()
    return resp.json()


with tab_search:
    st.subheader("Search ads")
    query = st.text_input("Enter search query", value="iPhone 12 128gb")
    limit = st.slider("Results", min_value=1, max_value=10, value=5)
    if st.button("Search"):
        started = time.time()
        with st.spinner("Searching..."):
            try:
                data = call_api("GET", "/search", params={"q": query, "limit": limit})
                elapsed = time.time() - started
                st.success(f"Found {len(data['results'])} results in {elapsed:.2f}s")
                for item in data["results"]:
                    st.markdown(f"**{item['title']}** (score={item.get('score', 0):.3f})")
                    st.write(item["description"])
                    meta = []
                    if item.get("category"):
                        meta.append(f"Category: {item['category']}")
                    if item.get("price"):
                        meta.append(f"Price: {item['price']}")
                    if meta:
                        st.caption(" | ".join(meta))
                    st.divider()
            except Exception as exc:  # pylint: disable=broad-except
                st.error(f"Search failed: {exc}")

with tab_add:
    st.subheader("Add a new ad (queues indexing)")
    with st.form("add_ad_form"):
        title = st.text_input("Title")
        description = st.text_area("Description")
        category = st.text_input("Category", value="electronics")
        price = st.number_input("Price", min_value=0.0, step=1.0)
        submitted = st.form_submit_button("Queue for indexing")
        if submitted:
            payload = {
                "title": title,
                "description": description,
                "category": category,
                "price": price,
            }
            try:
                call_api("POST", "/index", json=payload)
                st.success("Ad queued for indexing 🎉")
            except Exception as exc:  # pylint: disable=broad-except
                st.error(f"Failed to queue ad: {exc}")

with tab_analytics:
    st.subheader("System stats")
    try:
        stats = call_api("GET", "/stats")
        st.metric("Ads in catalog", stats["ads_total"])
        st.metric("Searches logged", stats["search_logs"])
    except Exception as exc:  # pylint: disable=broad-except
        st.error(f"Failed to load stats: {exc}")

    st.caption("Grafana available at http://localhost:3000 (admin/admin)")

