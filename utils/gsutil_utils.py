
import subprocess
from pathlib import Path


class GsutilUtils:

    @staticmethod
    def upload_files_to_bucket(local_files: list[str], bucket_folder: str) -> list[str]:
        bucket_folder = bucket_folder.rstrip("/")
        uploaded = []

        for file_path in local_files:
            filename = Path(file_path).name
            gcs_path = f"{bucket_folder}/{filename}"
            try:
                subprocess.run(
                    ["gsutil", "cp", file_path, gcs_path],
                    check=True,
                )
                print(f"uploaded {file_path} → {gcs_path}")
                uploaded.append(gcs_path)
            except subprocess.CalledProcessError as err:
                print(f"error uploading file: {err}")

        return uploaded

    @staticmethod
    def upload_file(local_path: str, bucket_folder: str) -> str:
        uris = GsutilUtils.upload_files_to_bucket([local_path], bucket_folder)
        if not uris:
            raise RuntimeError(f"[gsutil] failed to upload {local_path}")
        return uris[0]


if __name__ == "__main__":

    root = Path.cwd()

    BUCKET_REFERENCE_PATH = "gs://wowvideo-ml-test/videos_example/"

    frames = [
        str(root / "images_ref/wb_last_frame.png"),
        str(root / "images_ref/wb_start_frame.png"),
    ]

    GsutilUtils.upload_files_to_bucket(frames, BUCKET_REFERENCE_PATH)
