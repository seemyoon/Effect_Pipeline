import os
import time
import base64
import uuid
import subprocess
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from custom_types.veo_body import VeoBody
from custom_types.vertex_models import VeoModels

load_dotenv()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "service-account-key.json"


class VeoVideoGeneration:
    def __init__(self):
        self.project_id = os.environ.get("PROJECT_ID")
        self.location = os.environ.get("LOCATION", "us-central1")

        # Vertex AI auth — uses GOOGLE_APPLICATION_CREDENTIALS env var
        self.client = genai.Client(
            vertexai=True,
            project=self.project_id,
            location=self.location,
        )

    def generate_video(self, params: VeoBody) -> str:
        print(f"[veo] starting generation — model={params.model_name}")

        image = types.Image(
            gcs_uri=params.image_gcs_uri,
            mime_type="image/png",
        )

        last_frame = None
        if params.last_frame_gcs_uri:
            last_frame = types.Image(
                gcs_uri=params.last_frame_gcs_uri,
                mime_type="image/png",
            )

        config = types.GenerateVideosConfig(
            aspect_ratio=params.aspect_ratio,
            number_of_videos=params.number_of_videos,
            duration_seconds=params.duration_seconds,
            resolution=params.resolution,
            enhance_prompt=params.enhance_prompt,
            generate_audio=params.generate_audio,
            last_frame=last_frame,
        )

        operation = self.client.models.generate_videos(
            model=params.model_name,
            prompt=params.prompt,
            image=image,
            config=config,
        )

        print("[veo] generation started, polling...")

        while not operation.done:
            print("[veo] not ready, waiting 15s...")
            time.sleep(15)
            operation = self.client.operations.get(operation=operation)

        if operation.error:
            raise RuntimeError(f"[veo] generation failed: {operation.error}")

        video = operation.response.generated_videos[0]
        raw = video.video.video_bytes
        print(f"[veo] type: {type(raw)}, length: {len(raw)}")

        if isinstance(raw, bytes):
            video_bytes = raw
        else:
            video_bytes = base64.b64decode(raw)

        return self.save(video_bytes)

    @staticmethod
    def save(video_bytes: bytes, output_dir: str = "output") -> str:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        file_path = output_path / f"{uuid.uuid4()}.mp4"
        file_path.write_bytes(video_bytes)
        print(f"[veo] saved at: {file_path}")
        return str(file_path)

    @staticmethod
    def upload_to_gcs(local_path: str, gcs_uri: str) -> str:
        result = subprocess.run(
            ["gsutil", "cp", local_path, gcs_uri],
            check=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"[veo] gsutil upload failed: {result.stderr}")
        print(f"[veo] uploaded {local_path} → {gcs_uri}")
        return gcs_uri


if __name__ == "__main__":
    veo = VeoVideoGeneration()

    result_test = veo.generate_video(
        VeoBody(
            prompt=(
                "MLS, low_angle. A woman with blonde hair, wearing a gold crop top "
                "and black baggy pants, stands upright on a concrete surface. "
                "An abrupt magical trigger — human_to_water_wave effect erupts from "
                "her lower body (waist/legs), expanding radially outward in a large "
                "circular wave pattern across the ground. "
                "Transparent water with significant force, frothy white crest, "
                "powerful fast-moving ocean wave. "
                "Camera slight pan up following the wave. "
                "Natural sunlight from behind, bright mood. "
                "Palette: blue, beige, white with gold accents. "
                "Motion: real_time. Peak at 1.5-2s, wave fully engulfing the subject."
            ),
            image_gcs_uri="gs://wowvideo-ml-test/wb_start_frame.png",
            last_frame_gcs_uri="gs://wowvideo-ml-test/wb_last_frame.png",
            model_name=VeoModels.VEO_3_1,
            duration_seconds=8,
            aspect_ratio="16:9",
            resolution="720p",
            enhance_prompt=True,
            generate_audio=False,
        )
    )

    print("saved at:", result_test)
