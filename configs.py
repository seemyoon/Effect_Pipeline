from api_types.kling_config import KlingConfig
from api_types.kling_models import KlingModels

configs = KlingConfig(
    prompt="Generate a video where a person transforms fluidly into water and reforms as another person, with smooth, continuous motion, magical flow, and ethereal lighting.",
    image="images/wb_1_frame.png",
    image_tail="images/wb_2_frame.png",
    model_name=KlingModels.KLING_V2_1,
    duration="5", #"10"
    mode="pro", # std
    sound="off",  # only for KLING_V2_6 model
)
