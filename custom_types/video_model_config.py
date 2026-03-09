from dataclasses import dataclass
from typing import Literal

from custom_types.kling_models import KlingModels


@dataclass
class KlingConfig:
    prompt: str
    image: str
    image_tail: str
    model_name: KlingModels
    cfg_scale: float
    duration: Literal["5", "10"]
    mode: Literal["std", "pro"]
    sound: Literal["on", "off"] = "off"
