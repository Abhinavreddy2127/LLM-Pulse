
import pandas as pd
import numpy as np
import os

np.random.seed(42)

n = 1000

data = pd.DataFrame({
    "request_id": range(1, n + 1),

    "timestamp": pd.date_range(
        start="2026-12-01",
        periods=n,
        freq="5min"
    ),

    "model": np.random.choice(
        ["GPT", "Gemini", "Llama"], n
    ),

    "input_tokens": np.random.randint(50, 1000, n),

    "output_tokens": np.random.randint(20, 500, n),

    "latency": np.round(
        np.random.uniform(0.5, 5, n), 2
    ),

    "status": np.random.choice(
        ["Success", "Failed"],
        n,
        p=[0.95, 0.05]
    )
})

data["total_tokens"] = (
    data["input_tokens"] + data["output_tokens"]
)

data["cost"] = data["total_tokens"] * 0.000002

os.makedirs("data", exist_ok=True)

data.to_csv("data/llm_logs.csv", index=False)

print("Dataset generated successfully!")
print(data.head())
