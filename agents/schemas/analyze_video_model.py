from pydantic import BaseModel, Field


class VideoAnalysis(BaseModel):
    subject: str = Field(description="Who/what is in the video, position and initial appearance")

    effect_type: str = Field(description=(
        "2-4 word snake_case name for the SPECIFIC effect. "
        "e.g. water_column_bending, human_to_smoke_dissolution, "
        "gold_dust_spiral, crystal_body_growth, liquid_metal_pour"
    ))
    effect_description: str = Field(description="One sentence — what transforms into what and how")
    effect_origin: str = Field(description="Exact point where effect initiates on subject or frame")
    effect_motion: str = Field(description="How the effect moves and spreads over time")
    effect_physics: str = Field(description="Physical behavior — force, density, transparency, direction")
    effect_phases: list[str] = Field(description=(
        "List of phase strings e.g. "
        "['initiation 0-0.5s: arms raise', 'build 0.5-2s: water rises', "
        "'peak 2-3s: full column', 'dissipation 3-5s: droplets fall']"
    ))

    effect_direction: str = Field(description=(
        "Direction the effect travels. e.g. "
        "left_to_right, right_to_left, bottom_to_top, "
        "center_outward, top_to_bottom, diagonal_left"
    ))
    effect_start_position: str = Field(description=(
        "Exact screen position where effect begins. e.g. "
        "left_edge, right_side_of_subject, bottom_frame, "
        "subject_left_shoulder, ground_level_left"
    ))
    effect_spread_pattern: str = Field(description=(
        "How the effect spreads spatially. e.g. "
        "sweeps_left_to_right, expands_from_center, "
        "rises_vertically, diagonal_sweep_bottom_left_to_top_right"
    ))

    camera_shot: str = Field(description="ECU|CU|MCU|MS|MLS|LS|ELS")
    camera_angle: str = Field(description="eye_level|low_angle|high_angle|dutch|overhead")
    camera_move: str = Field(description="Full movement arc description")

    lighting_key: str = Field(description="Direction, quality, changes during effect")
    lighting_mood: str = Field(description="dramatic|soft|harsh|magical|natural|dark")

    palette_dominant: str = Field(description="2-3 dominant colors")
    palette_accent: str = Field(description="1-2 accent colors")

    timing_trigger: str = Field(description="What initiates the effect")
    timing_peak: str = Field(description="When and what happens at peak intensity")
    motion_style: str = Field(description="slow_motion|real_time|fast|ramping")
    speed_ramps: str = Field(description="Speed change descriptions with timestamps, or 'none'")

    suggested_name: str = Field(description="snake_case label e.g. water_column_bending_lowangle_slowmo")
    confidence: float = Field(description="0.0-1.0 — how confident you are in this analysis")
