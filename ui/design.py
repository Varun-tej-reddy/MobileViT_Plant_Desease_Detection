import base64
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent
LOGO = """<div class="brand">Leaflens</div>"""


def styles():
    photo = base64.b64encode((ROOT / "assets/dew.jpg").read_bytes()).decode()
    return "<style>" + (ROOT / "style.css").read_text().replace("DEW_PHOTO", photo) + "</style>"


def heading(title, subtitle):
    st.html(f'<div class="heading"><h1>{title}</h1><p>{subtitle}</p></div>')
