"""
gsutil_utils.py — GCS upload utility.
Ported from JS GsutilUtils class.
"""

import subprocess
from pathlib import Path


class GsutilUtils:

    @staticmethod
    def upload_files_to_bucket(local_files: list[str], bucket_folder: str) -> list[str]:
        """
        Upload multiple local files to a GCS bucket folder.
        Ported from JS: execSync(`gsutil cp ${filePath} ${gcsPath}`, {stdio: "inherit"})

        stdio="inherit" equivalent in Python: no capture_output, no stdout/stderr redirect
        Output goes directly to terminal — same behavior as JS version.

        Returns list of GCS URIs for uploaded files.
        """
        bucket_folder = bucket_folder.rstrip("/")
        uploaded = []

        for file_path in local_files:
            filename = Path(file_path).name
            gcs_path = f"{bucket_folder}/{filename}"
            try:
                # no capture_output=True — stdout/stderr inherit from parent process
                # equivalent to {stdio: "inherit"} in JS execSync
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
        """Upload a single file, return GCS URI."""
        uris = GsutilUtils.upload_files_to_bucket([local_path], bucket_folder)
        if not uris:
            raise RuntimeError(f"[gsutil] failed to upload {local_path}")
        return uris[0]


if __name__ == "__main__":
    # python gsutil_utils.py
    BUCKET_REFERENCE_PATH = "gs://wowvideo-ml-test/videos_example/"

    frames = [
        "references/lamp_generated_image.png",
        "references/sofa_generated_image.png",
    ]

    GsutilUtils.upload_files_to_bucket(frames, BUCKET_REFERENCE_PATH)
