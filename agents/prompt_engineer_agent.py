"""
agents/prompt_engineer_agent.py

Specialist Agent 3: Kling Prompt Engineer
Job: given the resolved pattern data (from store manager), build the
     best possible Kling AI video prompt.

This agent knows Kling's prompt format deeply.
It can validate length, restructure for impact, and iterate until satisfied.
It knows nothing about frames, the store, or previous agents' decisions.
"""

import re
from langchain_core.tools import tool

from agents.base_agent import BaseAgent
from agents.state import PipelineState

MAX_KLING_CHARS = 2400

SYSTEM_PROMPT = f"""You are an expert Kling AI video prompt engineer.

You receive resolved effect pattern data and must build the highest-quality 
Kling AI video prompt possible. You know exactly how Kling responds to prompts.

Kling prompt principles:
- Lead with shot type and angle: "MCU, low angle." 
- Subject and initial state before the effect
- Trigger → effect → physics in one flowing sentence
- Camera movement described with direction and feel
- Lighting in one crisp phrase
- Color palette: dominant then accent
- Motion style (slow_motion / ramping / etc.) 
- End with the peak/climax moment

Tools available:
- build_prompt: assemble from structured fields
- validate_prompt: check length and quality, get feedback
- finalize_prompt: submit the final prompt (ends the loop)

Process:
1. Call build_prompt with all resolved data
2. Call validate_prompt — if issues found, rebuild with improvements
3. Call finalize_prompt when you're satisfied

Hard limit: {MAX_KLING_CHARS} characters. Never exceed this."""


def make_prompt_tools() -> list:
    built_prompts = []  # accumulate across iterations

    @tool
    def build_prompt(
        subject: str,
        effect_type: str,
        effect_subtype: str,
        effect_origin: str,
        effect_motion: str,
        effect_physics: str,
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
    ) -> str:
        """Assemble a Kling AI video prompt from structured effect data.

        Returns:
            The assembled prompt string with its character count.
        """
        parts = [
            f"{camera_shot}, {camera_angle}.",
            f"{subject}.",
            f"{timing_start} — {effect_type} {effect_subtype} effect erupts from {effect_origin}, {effect_motion}.",
            f"{effect_physics}.",
            f"Camera {camera_move}.",
            f"Lighting: {lighting_key}, {lighting_mood} mood.",
            f"Palette: {palette_dominant} with {palette_accent} accents.",
            f"Motion: {motion_style}.",
            f"{timing_peak}.",
        ]
        prompt = " ".join(p for p in parts if p.strip() not in (".", ""))

        if len(prompt) > MAX_KLING_CHARS:
            prompt = prompt[:MAX_KLING_CHARS]

        built_prompts.append(prompt)
        return f"PROMPT ({len(prompt)} chars):\n{prompt}"

    @tool
    def validate_prompt(prompt: str) -> str:
        """Validate a prompt for length, quality, and Kling compatibility.

        Args:
            prompt: The prompt string to validate.

        Returns:
            Validation report with issues and suggestions.
        """
        issues = []
        suggestions = []

        if len(prompt) > MAX_KLING_CHARS:
            issues.append(f"TOO LONG: {len(prompt)} chars (max {MAX_KLING_CHARS})")
            suggestions.append("Remove redundant phrases, shorten effect physics description")

        if len(prompt) < 100:
            issues.append("TOO SHORT: prompt lacks detail, Kling will hallucinate missing info")
            suggestions.append("Add more specific effect physics, camera move, or lighting")

        vague_words = ["some", "various", "nice", "good", "interesting", "beautiful"]
        found_vague = [w for w in vague_words if w in prompt.lower()]
        if found_vague:
            issues.append(f"VAGUE LANGUAGE: {found_vague}")
            suggestions.append("Replace with specific, concrete descriptors")

        if "camera" not in prompt.lower() and "push" not in prompt.lower() and "static" not in prompt.lower():
            issues.append("MISSING CAMERA MOVE: Kling performs better with explicit camera direction")

        status = "PASS" if not issues else "NEEDS_IMPROVEMENT"
        return f"STATUS: {status}\nISSUES: {issues}\nSUGGESTIONS: {suggestions}\nLENGTH: {len(prompt)}/{MAX_KLING_CHARS}"

    @tool
    def finalize_prompt(prompt: str) -> str:
        """Submit the final approved prompt. This ends the agent loop.

        Args:
            prompt: The final Kling-ready prompt string.

        Returns:
            Confirmation with the final prompt.
        """
        if len(prompt) > MAX_KLING_CHARS:
            prompt = prompt[:MAX_KLING_CHARS]
        return f"FINAL_PROMPT:{prompt}"

    return [build_prompt, validate_prompt, finalize_prompt]


class PromptEngineerAgent(BaseAgent):

    def run(self, state: PipelineState) -> PipelineState:
        analysis = state.get("analysis", {})
        matched_pattern = state.get("matched_pattern")
        physics_preset = state.get("physics_preset", "")
        decision = state.get("store_decision", "ADD_NEW")

        # use matched pattern fields if available, fall back to raw analysis
        source = matched_pattern if matched_pattern and decision in ("REUSE", "REFINE") else analysis

        tools = make_prompt_tools()
        executor = self._make_executor(tools, SYSTEM_PROMPT, max_iterations=6)

        result = executor.invoke({
            "input": (
                f"Build the best Kling prompt from this resolved effect data:\n\n"
                f"subject: {source.get('subject', analysis.get('subject', ''))}\n"
                f"effect_type: {source.get('effect_type', '')}\n"
                f"effect_subtype: {source.get('effect_subtype', '')}\n"
                f"effect_origin: {source.get('effect_origin', '')}\n"
                f"effect_motion: {source.get('effect_motion', '')}\n"
                f"effect_physics: {physics_preset or source.get('effect_physics', '')}\n"
                f"camera_shot: {source.get('camera_shot', 'MS')}\n"
                f"camera_angle: {source.get('camera_angle', 'eye_level')}\n"
                f"camera_move: {source.get('camera_move', 'static')}\n"
                f"lighting_key: {source.get('lighting_key', '')}\n"
                f"lighting_mood: {source.get('lighting_mood', 'dramatic')}\n"
                f"palette_dominant: {source.get('palette_dominant', '')}\n"
                f"palette_accent: {source.get('palette_accent', '')}\n"
                f"timing_start: {source.get('timing_start', '')}\n"
                f"timing_peak: {source.get('timing_peak', '')}\n"
                f"motion_style: {source.get('motion_style', 'real_time')}\n\n"
                f"Store decision was: {decision}. Build, validate, then finalize."
            )
        })

        # extract FINAL_PROMPT from output
        raw = result["output"]
        match = re.search(r"FINAL_PROMPT:(.*)", raw, re.DOTALL)
        if match:
            final_prompt = match.group(1).strip()
        else:
            # fallback: use the output itself if it looks like a prompt
            final_prompt = raw.strip()

        if len(final_prompt) > MAX_KLING_CHARS:
            final_prompt = final_prompt[:MAX_KLING_CHARS]

        logs = state.get("agent_logs", [])
        logs.append(f"[prompt_engineer] final prompt: {len(final_prompt)} chars")

        return {
            **state,
            "final_prompt": final_prompt,
            "agent_logs": logs,
        }
