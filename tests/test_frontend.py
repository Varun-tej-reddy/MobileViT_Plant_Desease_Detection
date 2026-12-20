from io import BytesIO
from unittest import TestCase
from unittest.mock import patch

from PIL import Image

from ui.client import api
from ui.preview import FULL_FRAME, PreviewError, preview_image


class PreviewTests(TestCase):
    def setUp(self):
        photo = Image.new("RGB", (96, 60), "green")
        photo.paste("red", (48, 0, 96, 30))
        data = BytesIO()
        photo.save(data, "PNG")
        self.file = data.getvalue()

    def test_full_photo_by_default(self):
        self.assertEqual(preview_image(self.file).size, (96, 60))
        self.assertEqual(preview_image(self.file, FULL_FRAME).size, (96, 60))

    def test_analysis_preview_uses_selected_area(self):
        frame = {"zoom": 2, "pan_x": 1, "pan_y": 0}
        preview = preview_image(self.file, frame)
        self.assertEqual(preview.size, (48, 30))
        self.assertEqual(preview.getcolors(), [(1440, (255, 0, 0))])

    def test_invalid_file(self):
        with self.assertRaises(PreviewError):
            preview_image(b"not a photo")

    @patch("ui.client.BASE", "http://localhost:8010/api/v1")
    @patch("ui.client.st")
    @patch("ui.client.requests.Session")
    def test_authenticated_request(self, session, st):
        st.session_state = {"auth": {"access_token": "test-only"}}
        client = session.return_value.__enter__.return_value
        client.request.return_value.json.return_value = []
        self.assertEqual(api("/history"), [])
        args, kwargs = client.request.call_args
        self.assertEqual(args, ("GET", "http://localhost:8010/api/v1/history"))
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-only")
