from enum import Enum


class KlingModels(str, Enum):
    KLING_V1_0 = "kling-v1"
    KLING_V1_5 = "kling-v1-5"
    KLING_V1_6 = "kling-v1-6"

    KLING_V2_0 = "kling-v2"
    KLING_V2_6 = "kling-v2-6"
    KLING_V2_1 = "kling-v2-1"

    KLING_V3 = "kling-v3"
    KLING_V3_OMNI = "kling-v3-omni"
