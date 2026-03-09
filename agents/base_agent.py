import os

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.system_prompt_storing import SystemPromptStoring

load_dotenv()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "service-account-key.json"


class BaseAgent:
    def __init__(
            self,
            model_name: str = "gemini-2.5-flash",
            temperature: float = 0.0,
    ):
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            project=os.environ["PROJECT_ID"],
            location=os.environ["LOCATION"],
        )
        self.system_prompt_storing = SystemPromptStoring()
        self.max_kling_chars: int = 2400

    def run(
            self,
            tools: list,
            system_prompt: str,
            input_text: str,
    ):
        tools_dict = {t.name: t for t in tools}
        llm_with_tools = self.llm.bind_tools(tools)

        messages: list[BaseMessage] = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=input_text),
        ]

        ai_message = llm_with_tools.invoke(messages)

        tool_call = ai_message.tool_calls[0]
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_call_id = tool_call["id"]

        print(f"[{self.__class__.__name__}] → {tool_name}({tool_args})")

        tool_fn = tools_dict.get(tool_name)
        if tool_fn is None:
            raise ValueError(f"Tool '{tool_name}' not found")

        observation = tool_fn.invoke(tool_args)
        print(f"[{self.__class__.__name__}] ← {str(observation)}")

        messages.append(
            ai_message)
        messages.append(ToolMessage(
            content=str(observation),
            tool_call_id=tool_call_id,
        ))

        return observation
