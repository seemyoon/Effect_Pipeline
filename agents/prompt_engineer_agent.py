from agents.base_agent import BaseAgent
from agents.tools import build_prompt


class PromptEngineerAgent(BaseAgent):
    def __init__(self):
        super().__init__()

    def run_agent(self, state: dict) -> dict:
        analysis = state.get("analysis", {})

        if not analysis:
            raise ValueError("[PromptEngineerAgent] analysis not found")

        tools = [build_prompt]

        raw = self.run(
            tools=tools,
            system_prompt=self.system_prompt_storing.kling_ai_video_prompt(
                self.max_kling_chars
            ),
            input_text=(
                f"Build the Kling prompt from this effect analysis:\n\n"
                f"subject: {analysis.get('subject', '')}\n"
                f"effect_type: {analysis.get('effect_type', '')}\n"
                f"effect_origin: {analysis.get('effect_origin', '')}\n"
                f"effect_motion: {analysis.get('effect_motion', '')}\n"
                f"effect_physics: {analysis.get('effect_physics', '')}\n"
                f"camera_shot: {analysis.get('camera_shot', 'MS')}\n"
                f"camera_angle: {analysis.get('camera_angle', 'eye_level')}\n"
                f"camera_move: {analysis.get('camera_move', 'static')}\n"
                f"lighting_key: {analysis.get('lighting_key', '')}\n"
                f"lighting_mood: {analysis.get('lighting_mood', 'dramatic')}\n"
                f"palette_dominant: {analysis.get('palette_dominant', '')}\n"
                f"palette_accent: {analysis.get('palette_accent', '')}\n"
                f"timing_start: {analysis.get('timing_trigger', '')}\n"
                f"timing_peak: {analysis.get('timing_peak', '')}\n"
                f"motion_style: {analysis.get('motion_style', 'real_time')}\n"
                f"speed_ramps: {analysis.get('speed_ramps', 'none')}\n"
                f"effect_start_position: {analysis.get('effect_start_position', '')}\n"
                f"effect_direction: {analysis.get('effect_direction', '')}\n"
                f"effect_spread_pattern: {analysis.get('effect_spread_pattern', '')}\n"
            ),
        )

        final_prompt = raw.strip()[:self.max_kling_chars]

        print(f"[prompt_engineer] prompt length: {len(final_prompt)} chars")

        logs = state.get("agent_logs", [])
        logs.append(f"[prompt_engineer] {len(final_prompt)} chars")

        return {
            "final_prompt": final_prompt,
            "agent_logs": logs,
        }


if __name__ == "__main__":
    # python -m agents.prompt_engineer_agent
    agent = PromptEngineerAgent()

    state_test = {
        "analysis": {
            'subject': 'A young woman with blonde hair, wearing a gold crop top and black baggy pants, standing on a paved outdoor surface with a metal railing behind her. She is facing the camera, positioned centrally.',
            'effect_type': 'human_to_water_wave_dissolution',
            'effect_description': "A woman's body rapidly dissolves and transforms into a large, transparent, turbulent water wave that expands outwards across the ground.",
            'effect_origin': "The center of the woman's body, specifically her torso.",
            'effect_motion': 'The water expands rapidly and symmetrically from her body, flowing outwards and downwards, covering the ground in a wide, breaking wave motion.',
            'effect_physics': 'The water initially appears transparent and ethereal, then quickly gains volume and turbulence, becoming an opaque, powerful breaking wave with significant splash and foam. It moves with high velocity.',
            'effect_phases': ['initiation 0-0.5s: woman stands still, a subtle shimmer begins around her torso',
                              'build 0.5-1.5s: transparent water rapidly expands from her body, obscuring her form and growing in volume',
                              'peak 1.5-2.5s: a large, turbulent water wave fully forms, crests, and spreads across the ground, completely replacing the woman',
                              'dissipation 2.5-3s: the wave continues to spread and flatten, losing its defined crest as it moves out of frame'],
            'camera_shot': 'MS',
            'camera_angle': 'low_angle',
            'camera_move': 'Starts static, then subtly pans downwards and slightly outwards to follow the expanding wave as it covers the ground.',
            'lighting_key': "Strong, direct sunlight from the upper right (viewer's perspective), creating bright highlights on the woman and the water, casting long shadows.",
            'lighting_mood': 'Bright', 'palette_dominant': 'blue, beige, white', 'palette_accent': 'gold, black',
            'timing_trigger': "No explicit external trigger; the effect appears to initiate spontaneously from the woman's body.",
            'timing_peak': 'Around 1.8-2.2 seconds, when the water wave is at its largest and most turbulent, completely filling the lower frame.',
            'motion_style': 'real_time', 'speed_ramps': 'none',
            'suggested_name': 'woman_to_water_wave_dissolution_lowangle_realtime', 'confidence': 0.95},
        "agent_logs": [],
    }
    result = agent.run_agent(state_test)

    print("final_prompt:", result["final_prompt"])
    print("logs        :", result["agent_logs"])
