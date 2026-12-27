import time
from functools import lru_cache

MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"

SAFE_PROMPTS = {
    "Tiger": "A tiger walking through a green forest",
    "Mountains": "Snow covered mountains at sunrise",
    "Ocean": "A peaceful ocean at sunset",
    "Space": "A colorful galaxy filled with stars",
    "Garden": "A beautiful garden filled with flowers",
    "Waterfall": "A waterfall surrounded by green trees",
    "Lamborghini": "A yellow Lamborghini sports car parked on a scenic mountain road",
    "Supercar": "A futuristic sports car in a showroom",
    "City": "A futuristic city skyline at night",
    "Forest": "A beautiful green forest with sunlight",
    "Beach": "A tropical beach with crystal clear water",
    "Robot": "A friendly futuristic robot",
    "Castle": "A fantasy castle surrounded by mountains"
}


@lru_cache(maxsize=1)
def load_model():

    import torch
    from diffusers import StableDiffusionPipeline

    if not torch.backends.mps.is_available():
        raise RuntimeError("Apple MPS is unavailable.")

    print("Loading Stable Diffusion model...")

    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float16
    )

    if pipe.safety_checker is None:
        raise RuntimeError("Safety checker unavailable.")

    pipe = pipe.to("mps")
    pipe.enable_attention_slicing()

    print("Model loaded successfully!")

    return pipe


def generate_local_image(subject):

    start = time.perf_counter()

    try:

        if subject not in SAFE_PROMPTS:
            raise ValueError("Unsupported image subject.")

        pipe = load_model()

        result = pipe(
            prompt=SAFE_PROMPTS[subject],
            height=512,
            width=512,
            num_inference_steps=25,
            guidance_scale=7.5
        )

        flags = result.nsfw_content_detected

        if not flags or any(flags):
            raise RuntimeError("Image did not pass safety checks.")

        return {
            "images": result.images,
            "response": "Image generated locally.",
            "model": MODEL_ID,
            "latency": round(time.perf_counter() - start, 3),
            "status": "Success",
            "error": ""
        }

    except Exception as error:

        return {
            "images": [],
            "response": "",
            "model": MODEL_ID,
            "latency": round(time.perf_counter() - start, 3),
            "status": "Failed",
            "error": str(error)
        }


if __name__ == "__main__":

    result = generate_local_image("Lamborghini")

    if result["status"] == "Success":

        result["images"][0].save(
            "test_local_generated.png"
        )

        print("Image generated successfully!")
        print("Latency:", result["latency"])
        print("Saved as test_local_generated.png")

    else:

        print("Error:", result["error"])