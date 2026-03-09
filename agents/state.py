from typing import TypedDict, Optional, List


class PipelineState(TypedDict):
    source_video: str
    start_frame: str
    last_frame: Optional[str]

    analysis: dict
    effect_type: str

    video_url: str
    video_path: str

    final_prompt: str

    agent_logs: List[str]
    errors: List[str]
