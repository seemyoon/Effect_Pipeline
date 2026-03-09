from dataclasses import dataclass
from typing import Literal, Optional
from custom_types.kling_models import KlingModels


@dataclass
class I2VBody:
    model_name: KlingModels
    mode: Literal["std", "pro"]
    duration: Literal["5", "10"]
    image: str
    prompt: str
    cfg_scale: str

    image_tail: Optional[str] = None
    sound: Optional[Literal["on", "off"]] = None

