from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

import streamlit as st

from ui.client import ApiError, api
from ui.design import LOGO, heading
from ui.editor import photo_editor
from ui.preview import PreviewError, preview_image
from ui.results import label, report


def new_scan():
    st.session_state.pop("result", None)
    st.session_state.pop("preview", None)
    st.session_state.seq = st.session_state.get("seq", 0) + 1
    st.session_state.page = "Scan"


def scanner():
    if "result" in st.session_state:
        with st.container(
            horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"
        ):
            heading("Scan result", "Saved to your history.")
            st.button("New scan", icon=":material/add:", on_click=new_scan, type="primary")
        left, right = st.columns([0.9, 1.8], gap="large")
        with left:
            st.image(st.session_state.preview, width="stretch")
            st.caption("Analyzed area")
        with right:
            report(st.session_state.result)
        return

    heading("Check a leaf", "Use a photo of cashew, cassava, maize or tomato.")
    left, right = st.columns([1.2, 1], vertical_alignment="center", gap="large")
    with right, st.container(key="capture"):
        mode = st.segmented_control(
            "Photo source",
            ["Upload", "Camera"],
            default="Upload",
            required=True,
            label_visibility="collapsed",
            width="stretch",
        )
        seq = st.session_state.get("seq", 0)
        if mode == "Upload":
            file = st.file_uploader(
                "Leaf photo",
                type=["jpeg", "jpg", "png", "webp"],
                key=f"file{seq}",
                label_visibility="collapsed",
            )
        else:
            file = st.camera_input("Take a photo", key=f"cam{seq}", label_visibility="collapsed")
        framing = None
        with left:
            if file is None:
                st.html("""<div class="photo"><div class="focus"></div><div class="photo-copy">
                    <span>Photo tip</span><strong>Keep the leaf in view.</strong>
                    <p>Start with the full photo. Zoom in only if you want a closer look.</p></div></div>""")
            else:
                try:
                    framing = photo_editor(file)
                except PreviewError as exc:
                    st.error(str(exc))
        chosen = st.selectbox(
            "Crop", ["Auto-detect", "Cashew", "Cassava", "Maize", "Tomato"], key=f"crop{seq}"
        )
        submitted = st.button(
            "Analyze leaf",
            type="primary",
            width="stretch",
            icon=":material/center_focus_strong:",
            disabled=framing is None,
        )
        st.html('<div class="privacy">Only the result is saved to your history.</div>')
    if submitted and framing is not None:
        form = framing.copy()
        if chosen != "Auto-detect":
            form["crop"] = chosen.lower()
        with st.spinner("Checking your leaf…"):
            result = api(
                "/predict",
                "POST",
                files={"file": ("leaf", file.getvalue(), file.type)},
                data=form,
                params={"top_k": 7},
            )
        st.session_state.result = result
        preview = preview_image(file.getvalue(), result)
        preview.thumbnail((1200, 1200))
        st.session_state.preview = preview
        st.rerun()


def history():
    heading("Scan history", "Open a scan to compare crop and condition scores.")
    pages = st.session_state.setdefault("pages", [None])
    entries = api("/history", params={"before": pages[-1], "limit": 11})
    if not entries:
        with st.container(key="empty"):
            st.html('<div class="empty">Your first scan will appear here.</div>')
            st.button("Scan a leaf", on_click=new_scan, type="primary")
        return
    for entry in entries[:10]:
        result = entry["result"]
        date = datetime.fromisoformat(entry["created_at"]).astimezone(ZoneInfo("Asia/Kolkata"))
        title = label(result["crop"]) + "  ·  " + label(result["prediction"]["label"])
        with st.expander(f"{title}　 ·　 {date:%d %b %Y, %I:%M %p} IST"):
            report(result)
    with st.container(horizontal=True, horizontal_alignment="center"):
        if len(pages) > 1 and st.button("Newer scans"):
            pages.pop()
            st.rerun()
        if len(entries) > 10 and st.button("Older scans"):
            pages.append(entries[9]["id"])
            st.rerun()


def account():
    profile = st.session_state.auth["user"]
    with st.container(key="profile"):
        heading("Your account", "Your profile and scans are stored on this Mac.")
        fields = [
            ("Full name", "full_name"),
            ("Username", "username"),
            ("Gmail", "gmail"),
            ("Phone", "phone"),
        ]
        rows = "".join(f"<div><span>{k}</span><b>{escape(profile[v])}</b></div>" for k, v in fields)
        st.html(f'<div class="details">{rows}</div>')
        if st.button("Sign out", icon=":material/logout:", width="stretch"):
            try:
                api("/auth/logout", "POST")
            finally:
                st.session_state.clear()
                st.rerun()


def workspace():
    with (
        st.container(key="bar"),
        st.container(
            key="nav",
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ),
    ):
        st.html(LOGO, width="content")
        page = st.segmented_control(
            "Navigation",
            ["Scan", "History", "Account"],
            key="page",
            default="Scan",
            required=True,
            label_visibility="collapsed",
        )
    with st.container(key="main"):
        if page != "History":
            st.session_state.pages = [None]
        try:
            {"Scan": scanner, "History": history, "Account": account}[page]()
        except ApiError as exc:
            st.error(str(exc))
