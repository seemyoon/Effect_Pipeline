from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

from agents.schemas.analyze_video_model import VideoAnalysis
from utils.encode_video import encode_video


def make_video_analysis_tools(video_path: str, llm) -> list:
    video_part = encode_video(video_path)

    # Gemini force to generate text that fits the schema.
    structured_llm = llm.with_structured_output(VideoAnalysis)

    @tool
    def analyze_video() -> str:
        """Analyze the reference video across all dimensions at once.

        Watches the full video and extracts effect, timing, camera,
        lighting, and palette in a single structured VLM call.

        Returns JSON string of the validated VideoAnalysis object.
        """
        msg = HumanMessage(
            content=[video_part]
        )

        result: VideoAnalysis = structured_llm.invoke([msg])
        return result.model_dump_json()

    return [analyze_video]


@tool
def build_prompt(
        subject: str,
        effect_type: str,
        effect_origin: str,
        effect_motion: str,
        effect_physics: str,
        effect_start_position: str,
        effect_direction: str,
        effect_spread_pattern: str,
        camera_shot: str,
        camera_angle: str,
        camera_move: str,
        lighting_key: str,
        lighting_mood: str,
        palette_dominant: str,
        palette_accent: str,
        timing_start: str,
        timing_peak: str,
        motion_style: str,
        speed_ramps: str = "none",
) -> str:
    """Assemble and return the final Kling AI video prompt.
    Call this once with all effect data. The result is the final prompt.
    """
    ramp_note = f" Speed: {speed_ramps}." if speed_ramps and speed_ramps != "none" else ""

    parts = [
        f"{camera_shot}, {camera_angle}.",
        f"{subject}.",
        f"{timing_start} — {effect_type} originates at {effect_origin}, "
        f"initiates at {effect_start_position}, sweeps {effect_direction}.",
        f"{effect_motion}. Spread: {effect_spread_pattern}.",
        f"{effect_physics}.",
        f"Camera {camera_move}.",
        f"Lighting: {lighting_key}, {lighting_mood} mood.",
        f"Palette: {palette_dominant} with {palette_accent} accents.",
        f"Motion: {motion_style}.{ramp_note}",
        f"{timing_peak}.",
    ]

    prompt = " ".join(p for p in parts if p.strip() not in (".", ""))

    return prompt
