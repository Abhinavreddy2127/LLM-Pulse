CREATE TABLE IF NOT EXISTS llm_logs (
    request_id VARCHAR(100) PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    model VARCHAR(100),
    input_tokens INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,
    latency DOUBLE PRECISION,
    status VARCHAR(20),
    cost DOUBLE PRECISION DEFAULT 0,
    error TEXT
);

CREATE TABLE IF NOT EXISTS image_logs (
    request_id VARCHAR(100) PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    model VARCHAR(100),
    images_generated INTEGER DEFAULT 0,
    latency DOUBLE PRECISION,
    status VARCHAR(20),
    error TEXT
);

CREATE TABLE IF NOT EXISTS alert_history (
    alert_id VARCHAR(64) PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    severity VARCHAR(20),
    type VARCHAR(100),
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);