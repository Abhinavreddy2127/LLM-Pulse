
import os
import time

from google import genai
from dotenv import load_dotenv

load_dotenv()


def generate_response(prompt):

    api_key = os.getenv("GEMINI_API_KEY")

    model_name = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

    start_time = time.perf_counter()

    try:

        if not api_key:
            raise ValueError("Gemini API key is missing.")

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        latency = time.perf_counter() - start_time

        usage = response.usage_metadata

        input_tokens = (
            getattr(usage, "prompt_token_count", 0) or 0
        )

        output_tokens = (
            getattr(usage, "candidates_token_count", 0) or 0
        )

        total_tokens = (
            getattr(usage, "total_token_count", 0)
            or input_tokens + output_tokens
        )

        return {
            "response": response.text or "",
            "model": model_name,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "latency": round(latency, 3),
            "status": "Success",
            "error": ""
        }

    except Exception as error:

        return {
            "response": "",
            "model": model_name,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "latency": round(
                time.perf_counter() - start_time, 3
            ),
            "status": "Failed",
            "error": str(error)
        }
