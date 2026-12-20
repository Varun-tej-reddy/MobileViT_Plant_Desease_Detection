# Frontend file guide

The web client is a Streamlit application. Its Python process sends HTTP requests to the API. The browser uses JavaScript only for the interactive image preview. Neither the model packages nor the database connector are required here.

```text
Browser → Streamlit → ui/client.py → REST API
         ↑                            │
         └──────── JSON response ──────┘
```

### How the image editor works

- A new upload or camera image begins at **1×**, showing the whole photo. Only pressing **Analyze leaf** triggers a prediction.
- The zoom range is **1× to 4×** in steps of 0.1. Drag the magnified photo to move it, or focus the photo and use arrow keys to move the viewing area. **Reset** restores the whole photo.
- The browser renders a lightweight preview. The backend uses the original file. Both compute the frame using the original dimensions after EXIF orientation correction.
- At 2×, the selected area spans half the width and half the height. A value of 0 for `pan_x` aligns the frame to the left, 0.5 centers it, and 1 aligns it to the right. The same range applies vertically from top to bottom with `pan_y`. At 1× there is no travel.
- Both models get the same processed tensor. With an explicit crop choice in Leaflens, the router still ranks all four crops. The selected crop determines the condition model.
- The saved JSON includes the frame settings. Older records with zoom alone use centered coordinates. The history table does not store photos, so old scans show scores without an editable copy of the image.

### Frontend

| File | What it does |
| --- | --- |
| [icon.png](icon.png) | Browser icon used by the web app. |
| [streamlit_app.py](streamlit_app.py) | The web entry point. Sets page options and switches between authentication and the signed-in workspace. |
| [ui/auth.py](ui/auth.py) | Registration, sign-in, validation messages and session initialization. |
| [ui/workspace.py](ui/workspace.py) | Scan, History and Account navigation. Connects upload, camera, preview, crop selection, prediction, pagination and sign-out. |
| [ui/editor.py](ui/editor.py) | Creates the Streamlit editor component, prepares a preview and reads zoom and position for each photo. |
| [ui/editor.js](ui/editor.js) | Draws the live canvas and handles the zoom slider, dragging, keyboard movement and Reset. |
| [ui/editor.css](ui/editor.css) | Styles the editor controls, cursor, focus indicators and mobile layout. |
| [ui/client.py](ui/client.py) | Makes HTTP requests to FastAPI, adds the bearer token and handles errors and expired sessions. |
| [ui/results.py](ui/results.py) | Formats crop and condition scores, confidence bars, manual-choice differences and display names. |
| [ui/design.py](ui/design.py) | Loads the shared stylesheet and cover image, and defines the brand and heading helpers. |
| [ui/style.css](ui/style.css) | Main layout, typography, controls, transitions, navigation and responsive styling. |
| [ui/assets/dew.jpg](ui/assets/dew.jpg) | Decorative leaf photograph for sign-in and the empty scanner. |
| [.streamlit/config.toml](.streamlit/config.toml) | Streamlit theme, loopback binding, upload limit and local server options. |

### Preview, settings and tests

| File | Role |
| --- | --- |
| [ui/preview.py](ui/preview.py) | Decodes an oriented preview and displays the region returned by the API. |
| [ui/__init__.py](ui/__init__.py) | Marks the UI folder as a Python package. |
| [start.command](start.command) | Starts only the Streamlit process. |
| [requirements.txt](requirements.txt) | Client dependencies for Streamlit, HTTP, photo display and time zones. |
| [pyproject.toml](pyproject.toml) | Frontend code formatting and lint settings. |
| [.gitignore](.gitignore) | Excludes private settings, Python environments and caches. |
| [tests/test_frontend.py](tests/test_frontend.py) | Tests the 1× default, zoom, invalid images and authenticated HTTP calls. |
| [README.md](README.md) | Setup, runtime configuration and usage. |
| [ARCHITECTURE.md](ARCHITECTURE.md) | This file guide. |
