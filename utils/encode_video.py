import base64
from pathlib import Path

def encode_video(video_path: str) -> dict:
    with open(video_path, 'rb') as file:
        b64 = base64.b64encode(file.read()).decode("utf-8")
    ext = Path(video_path).suffix.lower().lstrip(".")
    mime = {
        "mp4": "video/mp4",
        "mov": "video/quicktime",
        "webm": "video/webm",
        "avi": "video/avi"
    }.get(ext, "video/mp4")

    return {
        "type": "media",
        "data": b64,
        "mime_type": mime,
    }