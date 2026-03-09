from langgraph.graph import StateGraph, END

from agents.prompt_engineer_agent import PromptEngineerAgent
from agents.state import PipelineState
from agents.video_analysis_agent import VideoAnalysisAgent
from agents.video_generator_node import VideoGenerationNode


class EffectPipeline:
    def __init__(self):
        self.analyzer = VideoAnalysisAgent()
        self.prompt_engineer = PromptEngineerAgent()
        self.video_generator = VideoGenerationNode()

        self.graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(
            PipelineState)  # type: ignore
        graph.add_node("video_analyzer",
                       self.analyzer.run_agent)  # type: ignore
        graph.add_node("prompt_engineer",
                       self.prompt_engineer.run_agent)  # type: ignore
        graph.add_node("video_generator", self.video_generator.run_video_generation)  # type: ignore

        graph.set_entry_point("video_analyzer")
        graph.add_edge("video_analyzer", "prompt_engineer")
        graph.add_edge("prompt_engineer", "video_generator")
        graph.add_edge("video_generator", END)

        return graph.compile()

    def run(
            self,
            source_video: str,
            start_frame: str,
            last_frame: str = None,
    ) -> dict:
        print("\n" + "=" * 60)
        print("EFFECT PIPELINE — starting")
        print(f"video  : {source_video}")
        print("=" * 60)

        initial_state: PipelineState = {
            "source_video": source_video,
            "start_frame": start_frame,
            "last_frame": last_frame,
            "analysis": {},
            "effect_type": "",
            "final_prompt": "",
            "video_url": "",
            "video_path": "",
            "agent_logs": [],
            "errors": [],
        }

        final_state = self.graph.invoke(initial_state)  # type: ignore

        print("\n" + "=" * 60)
        print(f"prompt : {len(final_state.get('final_prompt', ''))} chars")
        print(f"video  : {final_state.get('video_path', '')}")
        print("=" * 60)
        print("trace:")
        for log in final_state.get("agent_logs", []):
            print(f"  {log}")

        return {
            "prompt": final_state["final_prompt"],
            "analysis": final_state["analysis"],
            "video_url": final_state.get("video_url", ""),
            "video_path": final_state.get("video_path", ""),
            "agent_logs": final_state["agent_logs"],
        }


if __name__ == "__main__":
    # python -m agents.orchestrator
    pipeline = EffectPipeline()

    result = pipeline.run(
        source_video="./video_ref/wb_video.mp4",
        start_frame="./images_ref/wb_start_frame.png",
        last_frame="./images_ref/wb_last_frame.png",
    )

    print("prompt    :", result["prompt"])
    print("video_url :", result["video_url"])
    print("video_path:", result["video_path"])
    print("agent_logs:", result["agent_logs"])
