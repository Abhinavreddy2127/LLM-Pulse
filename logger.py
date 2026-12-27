import os
import uuid
import pandas as pd

from datetime import datetime
from database import save_llm_log, save_image_log

from observability import trace_request
# CREATE DATA DIRECTORY

os.makedirs("data", exist_ok=True)


# SAVE RECORD TO CSV

def save_to_csv(record, file_path):

    df = pd.DataFrame([record])

    df.to_csv(
        file_path,
        mode="a",
        header=not os.path.exists(file_path),
        index=False
    )


# TEXT AND IMAGE ANALYSIS LOGGING

def log_request(result):

    input_tokens = result.get("input_tokens", 0)
    output_tokens = result.get("output_tokens", 0)

    # Estimated pricing

    input_cost = (input_tokens / 1000000) * 0.30
    output_cost = (output_tokens / 1000000) * 2.50

    total_cost = input_cost + output_cost

    record = {
        "request_id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "model": result.get("model", "Unknown"),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": result.get(
            "total_tokens",
            input_tokens + output_tokens
        ),
        "latency": result.get("latency", 0),
        "status": result.get("status", "Failed"),
        "cost": total_cost,
        "error": result.get("error", "")
    }

    # SAVE TO CSV

    save_to_csv(record, "data/live_logs.csv")

    # SAVE TO POSTGRESQL

    try:

        save_llm_log(record)

        print("LLM request saved to PostgreSQL.")

    except Exception as error:

        print("Database logging failed:", type(error).__name__)
        print("Record preserved in CSV.")

    trace_request(result, record)
    return record


# IMAGE GENERATION LOGGING

def log_image_request(result):

    record = {
        "request_id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "model": result.get("model", "Unknown"),
        "images_generated": len(result.get("images", [])),
        "latency": result.get("latency", 0),
        "status": result.get("status", "Failed"),
        "error": result.get("error", "")
    }

    # SAVE TO CSV

    save_to_csv(record, "data/image_logs.csv")

    # SAVE TO POSTGRESQL

    try:

        save_image_log(record)

        print("Image request saved to PostgreSQL.")

    except Exception as error:

        print("Database logging failed:", type(error).__name__)
        print("Record preserved in CSV.")

    return record