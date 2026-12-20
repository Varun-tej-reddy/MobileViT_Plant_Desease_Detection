from pathlib import Path

import streamlit as st
from PIL import Image

from ui.auth import authentication
from ui.design import styles

with Image.open(Path(__file__).with_name("icon.png")) as favicon:
    favicon.thumbnail((64, 64), Image.Resampling.LANCZOS)
    st.set_page_config(
        page_title="Leaflens · Crop health",
        page_icon=favicon,
        layout="wide",
        initial_sidebar_state="collapsed",
    )

st.html(styles())
if "auth" not in st.session_state:
    authentication()
else:
    from ui.workspace import workspace

    workspace()
