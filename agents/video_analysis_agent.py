import json

from agents.base_agent import BaseAgent
from agents.state import PipelineState
from agents.system_prompt_storing import SystemPromptStoring
from agents.tools import make_video_analysis_tools


class VideoAnalysisAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.system_prompt_storing = SystemPromptStoring()

    def run_agent(self, state: PipelineState) -> dict:
        video_path = state.get("source_video", "")

        if not video_path:
            raise ValueError("[VideoAnalysisAgent] source_video is required")

        tools = make_video_analysis_tools(video_path, self.llm)

        raw = self.run(
            tools=tools,
            system_prompt=self.system_prompt_storing.system_prompt_video_analysis(),
            input_text=(
                f"Analyze this reference video and extract the full effect signature.\n"
            ),
        )

        try:
            clean = raw.strip().removeprefix("```json").removesuffix("```").strip()
            analysis = json.loads(clean)
            print("json analysis: ", analysis)
        except json.JSONDecodeError:
            analysis = {}

        logs = state.get("agent_logs", [])
        logs.append(
            f"[video_analyzer] effect={analysis.get('effect_type')} | "
            f"motion={analysis.get('motion_style')} | "
            f"ramps={analysis.get('speed_ramps', 'none')} | "
            f"confidence={analysis.get('confidence', '?')}"
        )

        return {
            "analysis": analysis,
            "effect_type": analysis.get("effect_type", "unknown"),
            "confidence": analysis.get("confidence", "unknown"),
            "motion_style": analysis.get("motion_style", "unknown"),
            "agent_logs": logs,
        }


if __name__ == "__main__":
    # python -m agents.video_analysis_agent
    agent = VideoAnalysisAgent()

    state_test: PipelineState = {
        "source_video": "./video_ref/wb_video.mp4",
        "agent_logs": [],
        "start_frame": "./images_ref/wb_start_frame.png",
        "last_frame": "./images_ref/wb_last_frame.png",
        "analysis": {},
        "video_url": "",
        "video_path": "",
        "effect_type": "",
        "final_prompt": "",
        "errors": [],
    }

    result = agent.run_agent(state_test)

    print("effect_type :", result["analysis"].get("effect_type"))
    print("confidence  :", result["analysis"].get("confidence"))
    print("motion_style:", result["analysis"].get("motion_style"))
    print("logs        :", result["agent_logs"])
