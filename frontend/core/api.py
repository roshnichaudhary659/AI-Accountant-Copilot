import os
import requests
import streamlit as st

def get_api_urls():
    configured_url = os.getenv("API_URL")
    urls = [configured_url] if configured_url else ["http://localhost:8000"]
    urls += [
        "http://backend:8000",
        "http://host.docker.internal:8000",
        "http://localhost:8000",
    ]
    return list(dict.fromkeys([u.rstrip("/") for u in urls if u]))


API_URLS = get_api_urls()


def post(path, json=None, files=None, timeout=(3, 60)):
    errors = []

    for url in API_URLS:
        try:
            return requests.post(url + path, json=json, files=files, timeout=timeout)
        except Exception as e:
            errors.append(f"{url}: {e}")

    st.error("Backend connection failed")
    st.code("\n".join(errors))
    st.stop()


def get(path, params=None, timeout=(3, 60)):
    errors = []

    for url in API_URLS:
        try:
            return requests.get(url + path, params=params, timeout=timeout)
        except Exception as e:
            errors.append(f"{url}: {e}")

    st.error("Backend connection failed")
    st.code("\n".join(errors))
    st.stop()


def read_json(res):
    if res.status_code != 200:
        st.error(res.text)
        st.stop()

    try:
        return res.json()
    except:
        st.error("Invalid JSON response")
        st.stop()