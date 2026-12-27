import os
import pandas as pd

from database import (
    save_llm_log,
    save_image_log,
    fetch_llm_logs,
    fetch_image_logs
)


def migrate_csv(path, save_function):

    if not os.path.exists(path):

        print("File not found:", path)
        return

    df = pd.read_csv(path)

    df["request_id"] = df["request_id"].astype(str)

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        format="mixed"
    )

    df["error"] = df["error"].fillna("")

    for record in df.to_dict(orient="records"):

        save_function(record)

    print("Migration processed:", path)
    print("Records processed:", len(df))


migrate_csv(
    "data/live_logs.csv",
    save_llm_log
)

migrate_csv(
    "data/image_logs.csv",
    save_image_log
)

print("Total LLM records:", len(fetch_llm_logs()))

print("Total image records:", len(fetch_image_logs()))