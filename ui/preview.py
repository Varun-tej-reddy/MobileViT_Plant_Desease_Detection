"""Client-side display of the selected image. The API receives the original bytes."""

from io import BytesIO

from PIL import Image, ImageOps

MAX_ZOOM = 4.0
FULL_FRAME = {"zoom": 1.0, "pan_x": 0.5, "pan_y": 0.5}


class PreviewError(ValueError):
    pass


def preview_image(content: bytes, frame: dict | None = None) -> Image.Image:
    """Orient the original, then display the frame returned by the API, if supplied."""
    try:
        with Image.open(BytesIO(content), formats=("JPEG", "PNG", "WEBP")) as photo:
            if photo.width * photo.height > 25_000_000:
                raise PreviewError("Choose an image with at most 25 million pixels.")
            if getattr(photo, "is_animated", False):
                raise PreviewError("Choose a still image.")
            ImageOps.exif_transpose(photo, in_place=True)
            if frame and frame["zoom"] > 1:
                # Use the same half-up pixel rounding as the editor canvas.
                w, h = (max(1, int(n / frame["zoom"] + 0.5)) for n in photo.size)
                x = int((photo.width - w) * frame["pan_x"] + 0.5)
                y = int((photo.height - h) * frame["pan_y"] + 0.5)
                return photo.crop((x, y, x + w, y + h)).convert("RGB")
            return photo.convert("RGB")
    except PreviewError:
        raise
    except (OSError, Image.DecompressionBombError, ValueError, SyntaxError, OverflowError) as exc:
        raise PreviewError("Choose a readable JPEG, PNG or WebP image.") from exc
