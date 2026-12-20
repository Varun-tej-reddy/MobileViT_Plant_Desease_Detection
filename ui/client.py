"""Server-side client. Only opaque session tokens cross the API boundary after sign-in."""

import os

import requests
import streamlit as st

BASE = os.environ.get("LEAFLENS_API_URL", "http://127.0.0.1:8010/api/v1").rstrip("/")


class ApiError(Exception):
    pass


def api(path, method="GET", **kwargs):
    session = st.session_state.get("auth")
    headers = {"Authorization": "Bearer " + session["access_token"]} if session else {}
    try:
        with requests.Session() as client:
            client.trust_env = False
            response = client.request(
                method,
                BASE + path,
                headers=headers,
                timeout=(3, 40),
                allow_redirects=False,
                **kwargs,
            )
    except requests.RequestException as exc:
        raise ApiError("Couldn’t reach the local server. Check that Leaflens is running.") from exc
    if response.status_code == 401 and session:
        st.session_state.clear()
        st.session_state.expired = True
        st.rerun()
    if not response.ok:
        try:
            detail = response.json()["detail"]
        except (ValueError, KeyError):
            detail = "The server couldn’t complete this request. Please try again."
        if isinstance(detail, list):
            issue = detail[0]
            field = str(issue["loc"][-1]).replace("_", " ").capitalize()
            message = issue["msg"].removeprefix("Value error, ")
            if field == "Username":
                message = "Use 3–32 letters, numbers or underscores."
            if field == "Password":
                message = "Use 8–128 characters."
            detail = f"{field} · {message}"
        raise ApiError(detail)
    if response.status_code != 204:
        return response.json()
