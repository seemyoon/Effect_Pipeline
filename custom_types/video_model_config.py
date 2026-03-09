from dataclasses import dataclass, field
from enum import Enum
from typing import Literal, Optional

from custom_types.kling_models import KlingModels
from custom_types.vertex_models import VeoModels


class VideoProvider(str, Enum):
    KLING = "kling"
    VEO = "veo"


@dataclass
class VideoGeneratorConfig:
    # ── shared ────
    provider: VideoProvider = VideoProvider.KLING
    image: str = ""
    image_tail: Optional[str] = None

    # ── Kling-specific —
    model_name: Optional[KlingModels] = None
    duration: Optional[Literal["3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15"]] = None
    mode: Optional[Literal["std", "pro"]] = None
    sound: Literal["on", "off"] = "off"
    cfg_scale: float = 0.5

    # ── Veo-specific —
    veo_model: Optional[VeoModels] = None
    veo_gcs_bucket: str = ""  # e.g. "gs://my-bucket/ref/"
    veo_duration: int = 8
    veo_aspect_ratio: str = "9:16" # 9:16 16:9
    veo_resolution: str = "720p"
    veo_audio: bool = False

    def __post_init__(self):
        if self.provider == VideoProvider.KLING:
            if self.model_name is None:
                self.model_name = KlingModels.KLING_V3
            if self.duration is None:
                self.duration = "5"
            if self.mode is None:
                self.mode = "pro"

        elif self.provider == VideoProvider.VEO:
            if self.veo_model is None:
                self.veo_model = VeoModels.VEO_3
            if not self.veo_gcs_bucket:
                raise ValueError(
                    "[VideoGeneratorConfig] veo_gcs_bucket is required for VEO provider. "
                    "e.g. veo_gcs_bucket='gs://my-bucket/ref/'"
                )
