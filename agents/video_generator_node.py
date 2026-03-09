"""
agents/video_generator_node.py — Final pipeline node: calls Kling API with the final prompt.
Not an agent — no LLM, no tools, no loop.
Just takes final_prompt from state and generates the video.
"""

import os
import base64

from agents.state import PipelineState
from custom_types.i2v_body import I2VBody
from kling_video_gen import KlingVideoGeneration
from image_gen_configs import configs


def run_video_generation(state: PipelineState) -> dict:
    """
    Plain function node — LangGraph calls this like any other node.
    Reads final_prompt + frame paths from state, calls Kling, returns video result.
    """
    final_prompt = state.get("final_prompt", "")
    start_frame  = state.get("start_frame", "")
    end_frame    = state.get("end_frame", None)

    if not final_prompt:
        raise ValueError("[video_generator] final_prompt is required")
    if not start_frame:
        raise ValueError("[video_generator] start_frame is required")

    # encode frames to base64 for Kling API
    with open(start_frame, "rb") as f:
        base64_image = base64.b64encode(f.read()).decode("utf-8")

    base64_image_tail = None
    if end_frame:
        with open(end_frame, "rb") as f:
            base64_image_tail = base64.b64encode(f.read()).decode("utf-8")

    # call Kling API
    kling = KlingVideoGeneration()
    video = kling.generate_video(
        I2VBody(
            prompt=final_prompt,
            image=base64_image,
            image_tail=base64_image_tail,
            model_name=configs.model_name,
            duration=configs.duration,
            mode=configs.mode,
            sound=configs.sound,
        )
    )

    saved_path = kling.download_video(video.url, "output")

    logs = state.get("agent_logs", [])
    logs.append(f"[video_generator] url={video.url} saved={saved_path}")

    print(f"[video_generator] VIDEO URL : {video.url}")
    print(f"[video_generator] saved at  : {saved_path}")

    return {
        "video_url":  video.url,
        "video_path": saved_path,
        "agent_logs": logs,
    }
