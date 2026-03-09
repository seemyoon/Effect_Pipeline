import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "service-account-key.json"


class PromptGeneration:
    def __init__(self, project_id: str, location: str):
        self.project_id = project_id
        self.location = location

        self.client_gemini = genai.Client(
            vertexai=True,
            project=self.project_id,
            location=self.location,
        )

    def gemini_prompt(self, user_input: str) -> str:
        return f"""
        Generate kling prompt for generating video.
        User input: {user_input}
        """

    def generate_kling_prompt(
        self,
        client: genai.Client,
        user_input: str,
        gemini_model: str,
    ) -> str:
        gemini_prompt = self.gemini_prompt(user_input)

        response = client.models.generate_content(
            model=gemini_model,
            contents=gemini_prompt,
            config={"max_output_tokens": 500}
        )

        return response.text
