import os
from dotenv import load_dotenv
from langfuse import get_client

load_dotenv(override=True)

langfuse = get_client()


def test_connection():
    try:
        if langfuse.auth_check():
            print("Langfuse connected successfully!")
        else:
            print("Langfuse authentication failed.")
    except Exception as error:
        print("Connection failed:", type(error).__name__)


def trace_request(result, record=None):

    record = record or {}

    try:
        with langfuse.start_as_current_observation(
            as_type="generation",
            name="LLM-Pulse-Request",
            model=result.get("model", "Unknown")
        ) as generation:

            generation.update(
                usage_details={
                    "input": result.get("input_tokens", 0),
                    "output": result.get("output_tokens", 0),
                    "total": result.get("total_tokens", 0)
                },
                metadata={
                    "latency_seconds": result.get("latency", 0),
                    "status": result.get("status", "Failed"),
                    "request_id": record.get("request_id", "")
                },
                level=(
                    "DEFAULT"
                    if result.get("status") == "Success"
                    else "ERROR"
                )
            )

            if "cost" in record:
                generation.update(
                    cost_details={
                        "total": float(record["cost"])
                    }
                )

        langfuse.flush()

        print("Request recorded in Langfuse.")

    except Exception as error:
        print("Langfuse tracing failed:", type(error).__name__)


if __name__ == "__main__":
    test_connection()