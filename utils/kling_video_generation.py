import os
import time
import jwt
import httpx
from pathlib import Path
from dotenv import load_dotenv

from custom_types.task_result_response import TaskData, TaskResult, VideoItem
from custom_types.i2v_body import I2VBody
from custom_types.kling_models import KlingModels

load_dotenv()


class KlingVideoGeneration:
    BASE_URL = "https://api-singapore.klingai.com"

    def __init__(self):
        self.access_key = self._get_env("ACCESS_KEY")
        self.secret_key = self._get_env("SECRET_KEY")
        print("access and secret keys loaded.")

        self.jwt_token = self._create_jwt_token(self.access_key, self.secret_key)
        print("jwt token created")

        self.client = httpx.Client(
            base_url=self.BASE_URL,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.jwt_token}",
            },
        )
        print("httpx client initialized.")

    def _get_env(self, name: str) -> str:
        value = os.environ.get(name)
        if not value:
            raise ValueError(f"{name} is not set")
        return value

    def _create_jwt_token(self, access_key: str, secret_key: str) -> str:
        now = int(time.time())
        payload = {
            "iss": access_key,
            "exp": now + 1800,
            "nbf": now - 5,
        }
        token = jwt.encode(
            payload,
            secret_key,
            algorithm="HS256",
            headers={"alg": "HS256", "typ": "JWT"},
        )
        return token

    def generate_video(self, params: I2VBody) -> VideoItem:
        print("starting video generation process...")

        if params.sound == "on" and params.model_name != KlingModels.KLING_V2_6:
            raise ValueError("Sound is only supported for model kling-v2-6")

        task_id = self.create_i2v_task(params)
        print(f"task created with ID: {task_id}")

        result = self.wait_for_result(task_id)
        print("video generation finished, result received.")

        return result

    def get_task(self, task_id: str) -> TaskData:
        response = self.client.get(f"/v1/videos/image2video/{task_id}")
        data = response.json()
        print(f"task response received: {data}")

        if data["code"] != 0:
            print(f"api returned error: {data['message']}")
            raise RuntimeError(data["message"])

        raw = data["data"]
        task_result = None
        if raw.get("task_result") and raw["task_result"].get("videos"):
            videos = [VideoItem(**v) for v in raw["task_result"]["videos"]]
            task_result = TaskResult(videos=videos)

        return TaskData(
            task_id=raw["task_id"],
            task_status=raw["task_status"],
            task_status_msg=raw.get("task_status_msg"),
            task_result=task_result,
        )

    def wait_for_result(self, task_id: str, interval_ms: int = 3000) -> VideoItem:
        print(f"waiting for task {task_id} to complete...")

        while True:
            task = self.get_task(task_id)
            print(f"current task status: {task.task_status}")

            if task.task_status == "succeed":
                print("task succeeded!")
                return task.task_result.videos[0]

            if task.task_status == "failed":
                print(f"task failed: {task.task_status_msg}")
                raise RuntimeError(task.task_status_msg or "video generation failed")

            print(f"task not ready yet, waiting {interval_ms}ms...")
            time.sleep(interval_ms / 1000)

    def create_i2v_task(self, params: I2VBody) -> str:
        print("creating I2V task...")

        body = {
            "model_name": params.model_name.value
            if isinstance(params.model_name, KlingModels)
            else params.model_name,
            "mode": params.mode or "pro",
            "duration": params.duration or "10",
            "image": params.image,
            "prompt": params.prompt,
            "cfg_scale": params.cfg_scale,
        }

        if params.image_tail:
            body["image_tail"] = params.image_tail
            print("image_tail detected — using start/end frame mode")

        if params.model_name == KlingModels.KLING_V2_6 and params.sound == "on":
            body["sound"] = "on"
            print("sound enabled for V2.6")
        else:
            body["sound"] = "off"


        response = self.client.post("/v1/videos/image2video", json=body)
        data = response.json()
        print(f"task creation response: {data}")

        if data["code"] != 0:
            print(f"failed to create task: {data['message']}")
            raise RuntimeError(data["message"])

        return data["data"]["task_id"]

    def download_video(self, url: str, output_dir: str = "output") -> str:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        filename = Path(url.split("?")[0]).name
        file_path = output_path / filename

        print(f"downloading video to: {file_path}")

        with httpx.stream("GET", url) as response:
            with open(file_path, "wb") as f:
                for chunk in response.iter_bytes():
                    f.write(chunk)

        print(f"download completed: {file_path}")
        return str(file_path)

    def __del__(self):
        if hasattr(self, "client"):
            self.client.close()
