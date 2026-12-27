
import os
import time
import io

from google import genai
from google.genai import types
from dotenv import load_dotenv
from PIL import Image

load_dotenv(override=True)


def get_client():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    return genai.Client(api_key=api_key)


# IMAGE GENERATION

def generate_image(prompt):

    start = time.perf_counter()
    model = os.getenv("GEMINI_IMAGE_MODEL", "")

    try:

        if not model:
            raise ValueError("Image model is not configured.")

        client = get_client()

        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"]
            )
        )

        images = []
        text = []

        for part in response.parts or []:

            if part.text:
                text.append(part.text)

            if part.inline_data is not None:

                if part.inline_data.mime_type.startswith("image/"):

                    image = Image.open(
                        io.BytesIO(part.inline_data.data)
                    )

                    images.append(image.copy())

        if not images:
            raise ValueError("No image returned.")

        return {
            "images": images,
            "response": "\n".join(text),
            "model": model,
            "latency": round(time.perf_counter() - start, 3),
            "status": "Success",
            "error": ""
        }

    except Exception as error:

        error_code = getattr(error, "code", None)

        if error_code == 429:
            message = (
                "Image generation quota unavailable. "
                "Please use Text + Images mode."
            )

        elif error_code == 403:
            message = "Image generation access denied."

        elif error_code == 400:
            message = "Invalid API configuration."

        elif error_code == 404:
            message = "Image model unavailable."

        elif isinstance(error, ValueError):
            message = str(error)

        else:
            message = type(error).__name__

        return {
            "images": [],
            "response": "",
            "model": model,
            "latency": round(time.perf_counter() - start, 3),
            "status": "Failed",
            "error": message
        }


# IMAGE ANALYSIS

def analyze_image(prompt, uploaded_file):

    start = time.perf_counter()

    model = os.getenv(
        "GEMINI_VISION_MODEL",
        os.getenv("GEMINI_MODEL")
    )

    try:

        client = get_client()

        image_part = types.Part.from_bytes(
            data=uploaded_file.getvalue(),
            mime_type=uploaded_file.type
        )

        response = client.models.generate_content(
            model=model,
            contents=[prompt, image_part]
        )

        usage = response.usage_metadata

        input_tokens = getattr(
            usage, "prompt_token_count", 0
        ) or 0

        output_tokens = getattr(
            usage, "candidates_token_count", 0
        ) or 0

        total_tokens = getattr(
            usage, "total_token_count", 0
        ) or (input_tokens + output_tokens)

        return {
            "response": response.text or "",
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "latency": round(time.perf_counter() - start, 3),
            "status": "Success",
            "error": ""
        }

    except Exception as error:

        return {
            "response": "",
            "model": model,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "latency": round(time.perf_counter() - start, 3),
            "status": "Failed",
            "error": type(error).__name__
        }