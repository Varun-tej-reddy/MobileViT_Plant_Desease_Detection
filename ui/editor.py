"""Live crop editor. Send the original file and the small framing object separately."""

from base64 import b64encode
from io import BytesIO
from pathlib import Path

import streamlit as st

from ui.preview import FULL_FRAME, MAX_ZOOM, preview_image

ROOT = Path(__file__).parent

_editor = st.components.v2.component(
    "leaflens_frame",
    html="""
    <section>
        <canvas tabindex="0" aria-label="Photo preview. Zoom in, then drag or use arrow keys to move the frame."></canvas>
        <div class="controls">
            <label for="zoom">Zoom</label>
            <input id="zoom" type="range" min="1" step="0.1" value="1" />
            <output for="zoom">1×</output>
            <button type="button" disabled>Reset</button>
        </div>
        <p>Full photo · Zoom in to adjust the area.</p>
    </section>""",
    css=(ROOT / "editor.css").read_text(),
    js=(ROOT / "editor.js").read_text(),
)


def photo_editor(file) -> dict[str, float]:
    # A fresh photo always gets its own controls, even if filenames are identical.
    key = f"frame_{file.file_id}"
    photo = preview_image(file.getvalue())
    width, height = photo.size
    photo.thumbnail((1800, 1800))
    jpeg = BytesIO()
    photo.save(jpeg, "JPEG", quality=92)
    saved = st.session_state.get(key)
    current = saved.frame if saved and saved.frame else FULL_FRAME.copy()
    result = _editor(
        key=key,
        data={
            "width": width,
            "height": height,
            "maxZoom": MAX_ZOOM,
            "src": "data:image/jpeg;base64," + b64encode(jpeg.getvalue()).decode(),
            "frame": current,
        },
        default={"frame": FULL_FRAME.copy()},
        on_frame_change=lambda: None,
    )
    return {name: float(result.frame[name]) for name in FULL_FRAME}
