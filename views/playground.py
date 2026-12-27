
import os
import io
import streamlit as st
import pandas as pd
import plotly.express as px
from local_image_api import generate_local_image, SAFE_PROMPTS
from llm_api import generate_response
from image_api import generate_image, analyze_image
from image_search import search_images
from logger import log_request, log_image_request
from database import fetch_image_logs

st.title("AI Playground")
st.caption("Multimodal AI interaction and performance monitoring")

# LIVE GEMINI CHATBOT
# ==========================================


# ==========================================
# MULTIMODAL AI CHATBOT
# ==========================================

st.header("Multimodal AI Playground")

mode = st.radio(
    "Select AI Mode",
    [
        "Text Chat",
        "Image Generation",
        "Text + Images",
        "Image Analysis"
    ],
    horizontal=True
)

prompt = st.text_area(
    "Enter your prompt",
    placeholder="Ask me anything...",
    key=f"prompt_{mode}"
)

uploaded_file = None

if mode == "Image Analysis":

    uploaded_file = st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:

        st.image(
            uploaded_file,
            caption="Uploaded Image",
            width=350
        )

        st.caption(
            "Only upload images you have permission "
            "to share with the API provider."
        )

if mode == "Image Generation":

    st.caption(
        "Image generation may incur API charges."
    )

if st.button("Generate Response"):

    if not prompt.strip():

        st.warning("Please enter a prompt.")

    elif mode == "Image Analysis" and uploaded_file is None:

        st.warning("Please upload an image.")

    elif (
        uploaded_file is not None
        and uploaded_file.size > 10 * 1024 * 1024
    ):

        st.warning("Please upload an image below 10 MB.")

    else:

        with st.spinner("Processing your request..."):

            related_images = []

            if mode == "Text Chat":

                result = generate_response(prompt)

                record = log_request(result)

            elif mode == "Image Generation":

                result = generate_image(prompt)

                record = log_image_request(result)

            elif mode == "Text + Images":

                result = generate_response(prompt)

                record = log_request(result)

                if result["status"] == "Success":

                    related_images = search_images(prompt)

            elif mode == "Image Analysis":

                result = analyze_image(
                    prompt,
                    uploaded_file
                )

                record = log_request(result)

            st.session_state["multi_result"] = {
                "mode": mode,
                "result": result,
                "record": record,
                "related_images": related_images
            }


# ==========================================
# DISPLAY AI RESPONSE
# ==========================================

saved = st.session_state.get("multi_result")

if saved and saved["mode"] == mode:

    result = saved["result"]

    record = saved["record"]

    if result["status"] == "Success":

        st.success("Request completed successfully!")

        if result.get("response"):

            st.subheader("AI Response")

            st.write(result["response"])

        # Display generated images

        if mode == "Image Generation":

            st.subheader("AI Generated Images")

            for index, image in enumerate(
                result["images"]
            ):

                st.image(
                    image,
                    width="stretch"
                )

                import io

                buffer = io.BytesIO()

                image.save(buffer, format="PNG")

                st.download_button(
                    label=f"Download Image {index + 1}",
                    data=buffer.getvalue(),
                    file_name=f"generated_{index + 1}.png",
                    mime="image/png",
                    key=f"image_download_{index}"
                )

            g1, g2 = st.columns(2)

            g1.metric(
                "Images Generated",
                len(result["images"])
            )

            g2.metric(
                "Generation Time",
                f"{result['latency']:.3f} s"
            )

        # Display text request metrics

        else:

            l1, l2, l3, l4 = st.columns(4)

            l1.metric(
                "Input Tokens",
                result["input_tokens"]
            )

            l2.metric(
                "Output Tokens",
                result["output_tokens"]
            )

            l3.metric(
                "Response Time",
                f"{result['latency']:.3f} s"
            )

            l4.metric(
                "Estimated Cost",
                f"${record['cost']:.6f}"
            )

        # Display relevant images

        if mode == "Text + Images":

            st.subheader("Related Images")

            images = saved["related_images"]

            if images:

                columns = st.columns(len(images))

                for column, image in zip(columns, images):

                    with column:

                        st.image(
                            image["image_url"],
                            caption=image["title"],
                            width="stretch"
                        )

                        if image["source"]:

                            st.link_button(
                                "View Source",
                                image["source"]
                            )

            else:

                st.info("No relevant images found.")

    else:

        st.error(
            "Request failed: " + result["error"]
        )


# ==========================================
# IMAGE GENERATION ANALYTICS
# ==========================================

try:
    image_df = fetch_image_logs()
    image_source = "PostgreSQL"
except Exception:
    image_df = pd.DataFrame()
    image_source = "Unavailable"
    if os.path.exists("data/image_logs.csv"):
        image_df = pd.read_csv("data/image_logs.csv")
        image_source = "CSV backup"

if not image_df.empty:
    with st.expander("Image Generation Analytics"):
        st.caption(f"Data source: {image_source}")

        i1, i2, i3, i4 = st.columns(4)

        i1.metric(
            "Image Requests",
            len(image_df)
        )

        i2.metric(
            "Images Generated",
            image_df["images_generated"].sum()
        )

        i3.metric(
            "Average Latency",
            f"{image_df['latency'].mean():.2f} s"
        )

        success = (
            image_df["status"] == "Success"
        ).mean() * 100

        i4.metric(
            "Success Rate",
            f"{success:.2f}%"
        )

        image_chart = px.bar(
            image_df,
            x="timestamp",
            y="latency",
            color="status",
            title="Image Generation Performance"
        )

        st.plotly_chart(
            image_chart,
            width="stretch"
        )

        st.dataframe(
            image_df,
            width="stretch"
        )

        st.download_button(
            "Download Image Analytics",
            image_df.to_csv(index=False),
            file_name="image_report.csv",
            mime="text/csv"
        )

st.divider()

# ==========================================
st.divider()

st.header("Local AI Image Generator")

st.caption(
    "Generate images using Stable Diffusion "
    "and Apple MPS acceleration."
)

subject = st.selectbox(
    "Select image subject",
    list(SAFE_PROMPTS.keys())
)

st.caption(SAFE_PROMPTS[subject])

if st.button("Generate Local Image", key="local_generate"):

    with st.spinner("Generating your image..."):

        result = generate_local_image(subject)

        record = log_image_request(result)

        st.session_state["local_image_result"] = result


if "local_image_result" in st.session_state:

    result = st.session_state["local_image_result"]

    if result["status"] == "Success":

        st.success("Image generated successfully!")

        for index, image in enumerate(result["images"]):

            st.image(
                image,
                caption="AI Generated Image"
            )

            buffer = io.BytesIO()
            image.save(buffer, format="PNG")

            st.download_button(
                label="Download Image",
                data=buffer.getvalue(),
                file_name=f"generated_{index}.png",
                mime="image/png",
                key=f"local_download_{index}"
            )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Generation Time",
            f"{result['latency']} s"
        )

        col2.metric(
            "Images Generated",
            len(result["images"])
        )

        col3.metric(
            "API Usage Cost",
            "$0.00"
        )

        st.caption(
            "Local computation still consumes electricity."
        )

    else:

        st.error(result["error"])