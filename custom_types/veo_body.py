from dataclasses import dataclass
from typing import Optional

from custom_types.vertex_models import VeoModels


@dataclass
class VeoBody:
    prompt: str
    image_gcs_uri: str
    model_name: VeoModels = VeoModels.VEO_3
    duration_seconds: int = 8
    aspect_ratio: str = "16:9"
    resolution: str = "720p"
    number_of_videos: int = 1
    enhance_prompt: bool = True
    generate_audio: bool = False
    last_frame_gcs_uri: Optional[str] = None
