# from custom_types.vertex_models import VeoModels
from custom_types.video_model_config import VideoGeneratorConfig, VideoProvider
from custom_types.kling_models import KlingModels

# Kling
configs = VideoGeneratorConfig(
    provider=VideoProvider.KLING,
    image="images_ref/wb_start_frame.png",
    image_tail="images_ref/wb_last_frame.png",
    model_name=KlingModels.KLING_V3,
    duration="5",
    mode="pro",
    cfg_scale=0.7,
)

# Veo
# configs = VideoGeneratorConfig(
#     provider=VideoProvider.VEO,
#     image="images_ref/wb_start_frame.png",
#     image_tail="images_ref/wb_last_frame.png",
#     veo_model=VeoModels.VEO_3_1,
#     veo_gcs_bucket="gs://wowvideo-ml-test/",
#     veo_duration=8,
#     veo_aspect_ratio= '9:16',
#     veo_audio=False,
# )

