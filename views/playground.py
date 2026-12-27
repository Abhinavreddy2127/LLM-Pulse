import streamlit as st
import time
import hmac

from google import genai
from google.genai import types

from cloud_config import ENABLE_LIVE_AI


st.title("🤖 AI Playground")
st.caption("LLM Pulse — Cloud AI Playground")


# ==========================================
# ACCESS CONTROL
# ==========================================

if not ENABLE_LIVE_AI:
    st.info("Live AI is currently disabled.")
    st.stop()

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    model = st.secrets["GEMINI_MODEL"]
    demo_password = st.secrets["DEMO_PASSWORD"]

    if not api_key or not demo_password:
        raise ValueError("Missing configuration")

except Exception:
    st.info("Live AI has not been configured.")
    st.stop()

password = st.text_input(
    "Demo access password",
    type="password"
)

if not hmac.compare_digest(password, demo_password):
    st.info("Authorized access is required for live AI.")
    st.stop()


# ==========================================
# AI MODES
# ==========================================

mode = st.radio(
    "Select AI Mode",
    [
        "Text Chat",
        "Image Analysis",
        "Image Generation"
    ],
    horizontal=True
)

if mode == "Image Generation":
    st.info(
        "Local Stable Diffusion requires Apple MPS "
        "and is available in the native version."
    )
    st.stop()

prompt = st.text_area(
    "Enter your prompt",
    max_chars=2000
)

uploaded_file = None

if mode == "Image Analysis":

    uploaded_file = st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file:

        if uploaded_file.size > 5 * 1024 * 1024:
            st.error("Maximum image size is 5 MB.")
            st.stop()

        st.image(uploaded_file, width=350)


# ==========================================
# REQUEST LIMITS
# ==========================================

if "last_request" not in st.session_state:
    st.session_state.last_request = 0

if "request_count" not in st.session_state:
    st.session_state.request_count = 0

st.caption(
    f"Session requests: "
    f"{st.session_state.request_count}/10"
)


# ==========================================
# GENERATE RESPONSE
# ==========================================

if st.button("Generate Response", type="primary"):

    if not prompt.strip():
        st.warning("Please enter a prompt.")
        st.stop()

    if mode == "Image Analysis" and uploaded_file is None:
        st.warning("Please upload an image.")
        st.stop()

    if st.session_state.request_count >= 10:
        st.warning("Session request limit reached.")
        st.stop()

    if time.time() - st.session_state.last_request < 15:
        st.warning("Please wait 15 seconds between requests.")
        st.stop()

    st.session_state.last_request = time.time()
    st.session_state.request_count += 1

    try:

        client = genai.Client(api_key=api_key)

        start = time.perf_counter()

        contents = prompt

        if mode == "Image Analysis":

            image_part = types.Part.from_bytes(
                data=uploaded_file.getvalue(),
                mime_type=uploaded_file.type
            )

            contents = [prompt, image_part]

        with st.spinner("Generating AI response..."):

            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    max_output_tokens=1024
                )
            )

        latency = round(
            time.perf_counter() - start, 3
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
        ) or input_tokens + output_tokens

        st.subheader("AI Response")

        st.write(
            response.text or "No text response returned."
        )

        st.divider()

        st.subheader("Request Analytics")

        a, b, c, d = st.columns(4)

        a.metric("Latency", f"{latency} s")
        b.metric("Input Tokens", input_tokens)
        c.metric("Output Tokens", output_tokens)
        d.metric("Total Tokens", total_tokens)

    except Exception as error:

        if getattr(error, "code", None) == 429:
            st.error("API quota exceeded.")
        else:
            st.error("AI request failed.")