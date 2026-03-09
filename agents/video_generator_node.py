import base64
from typing import Optional

from agents.state import PipelineState
from configs import configs
from custom_types.i2v_body import I2VBody
from custom_types.veo_body import VeoBody
from custom_types.video_model_config import VideoProvider
from utils.kling_video_generation import KlingVideoGeneration
from utils.veo_video_generation import VeoVideoGeneration


class VideoGenerationNode:
    def __init__(self):
        pass

    def run_video_generation(self, state: PipelineState) -> dict:
        final_prompt = state.get("final_prompt", "")
        start_frame = state.get("start_frame", "")
        last_frame = state.get("last_frame", None)

        if not final_prompt:
            raise ValueError("[video_generator] final_prompt is required")
        if not start_frame:
            raise ValueError("[video_generator] start_frame is required")

        provider = configs.provider
        print(f"[video_generator] provider: {provider}")

        if provider == VideoProvider.KLING:
            saved_path, video_url = self.generate_kling(
                final_prompt, start_frame, last_frame
            )
        elif provider == VideoProvider.VEO:
            saved_path, video_url = self.generate_veo(
                final_prompt, start_frame, last_frame
            )
        else:
            raise ValueError(f"[video_generator] unknown provider: {provider}")

        logs = state.get("agent_logs", [])
        logs.append(
            f"[video_generator] provider={provider} "
            f"saved={saved_path}"
        )

        print(f"[video_generator] saved at: {saved_path}")

        return {
            "video_url": video_url,
            "video_path": saved_path,
            "agent_logs": logs,
        }

    @staticmethod
    def generate_kling(
            prompt: str,
            start_frame: str,
            last_frame: Optional[str],
    ) -> tuple[str, str]:

        with open(start_frame, "rb") as f:
            base64_image = base64.b64encode(f.read()).decode("utf-8")

        base64_image_tail = None
        if last_frame:
            with open(last_frame, "rb") as f:
                base64_image_tail = base64.b64encode(f.read()).decode("utf-8")

        kling = KlingVideoGeneration()
        video = kling.generate_video(
            I2VBody(
                prompt=prompt,
                image=base64_image,
                image_tail=base64_image_tail,
                model_name=configs.model_name,
                duration=configs.duration,
                mode=configs.mode,
                sound=configs.sound,
                cfg_scale=configs.cfg_scale,
            )
        )

        saved_path = kling.download_video(video.url, "output")
        print(f"[video_generator] kling VIDEO URL: {video.url}")
        return saved_path, video.url

    @staticmethod
    def generate_veo(
            prompt: str,
            start_frame: str,
            last_frame: Optional[str],
    ) -> tuple[str, str]:

        veo = VeoVideoGeneration()

        gcs_image_uri = veo.upload_to_gcs(
            start_frame,
            f"{configs.veo_gcs_bucket}{start_frame.split('/')[-1]}"
        )

        gcs_last_frame_uri = None
        if last_frame:
            gcs_last_frame_uri = veo.upload_to_gcs(
                last_frame,
                f"{configs.veo_gcs_bucket}{last_frame.split('/')[-1]}"
            )

        saved_path = veo.generate_video(
            VeoBody(
                prompt=prompt,
                image_gcs_uri=gcs_image_uri,
                last_frame_gcs_uri=gcs_last_frame_uri,
                model_name=configs.veo_model,
                duration_seconds=configs.veo_duration,
                aspect_ratio=configs.veo_aspect_ratio,
                resolution=configs.veo_resolution,
                generate_audio=configs.veo_audio,
            )
        )

        return saved_path, ""
