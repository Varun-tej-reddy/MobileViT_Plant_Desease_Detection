# Leaflens · Streamlit frontend

Identify cashew, cassava, maize and tomato from a leaf photo. The Streamlit client lets you adjust the image, compare ranked results and review saved scans.

Start the [FastAPI backend](https://github.com/Varun-tej-reddy/mobileplant-api) first. That repository includes all five PyTorch checkpoints and MySQL setup.

## Fresh installation

From this folder with Python 3.12 installed, run the following.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run streamlit_app.py --server.port 8501
```

Open [Leaflens](http://127.0.0.1:8501) in your browser. The default API URL is `http://127.0.0.1:8010/api/v1`. Set `LEAFLENS_API_URL` to a different trusted API URL including `/api/v1` before launch if necessary. The client sends the bearer token to that URL. Use HTTPS for a remote server. The Streamlit host binds to loopback by default. Use `UI_PORT` to override port 8501 when using the launcher.

## Scanning

Create an account or sign in with your username or Gmail address. Choose a JPEG, PNG or WebP image or use the camera. Each new image opens at 1×. Zoom up to 4× and drag the preview or use the arrow keys to reposition it. Reset restores the full photo.

Select automatic routing or a crop, then choose **Analyze leaf**. The client submits the original photo and framing through HTTP. The API returns crop and condition scores. History shows saved results and the zoom used. The app keeps only a temporary preview in the browser session and does not save photos to MySQL.

## Tests

```sh
.venv/bin/python -m unittest discover -s tests -v
```

See [the frontend file guide](ARCHITECTURE.md) for the code layout.
