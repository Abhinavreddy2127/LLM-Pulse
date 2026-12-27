
# ⚡ LLM Pulse

### LLM Observability & Predictive Analytics Dashboard

LLM Pulse is an AI-powered observability and predictive analytics platform designed to monitor, analyze, and evaluate Large Language Model applications.

It combines artificial intelligence, machine learning, data science, database management, and DevOps into a unified interactive dashboard.

## 🚀 Features

- Interactive LLM performance dashboard
- Gemini-powered AI chatbot
- Local AI image generation using Stable Diffusion
- Multimodal image analysis
- Text and related image retrieval
- Real-time request logging
- Token consumption tracking
- Estimated API cost monitoring
- Advanced statistical analytics
- Machine learning-based anomaly detection
- Predictive cost forecasting
- Threshold-based monitoring and alerts
- System resource monitoring
- PostgreSQL database integration
- Langfuse observability integration
- Docker containerization

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Frontend | Streamlit, CSS |
| Artificial Intelligence | Google Gemini |
| Image Generation | Stable Diffusion |
| Deep Learning | PyTorch, Diffusers |
| Machine Learning | Scikit-learn |
| Data Analysis | Pandas, NumPy |
| Data Visualization | Plotly |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Observability | Langfuse |
| DevOps | Docker, Docker Compose |
| Hardware Acceleration | Apple Metal Performance Shaders |
| Version Control | Git, GitHub |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Dashboard]
    B --> C[AI Playground]
    B --> D[Analytics Engine]
    C --> E[Gemini API]
    C --> F[Stable Diffusion]
    C --> G[Image Analysis]
    E --> H[Request Logger]
    F --> H
    G --> H
    H --> I[PostgreSQL]
    H --> J[CSV Storage]
    H --> K[Langfuse]
    I --> D
    J --> D
    D --> L[Performance Analytics]
    D --> M[Isolation Forest]
    D --> N[Cost Forecasting]
    D --> O[Monitoring and Alerts]
```

## 📊 Dashboard Modules

### 1. Overview

- Total API requests
- Average response latency
- Token consumption
- Estimated API costs
- Success and failure rates
- Model distribution

### 2. AI Playground

- AI text chatbot
- Local image generation
- Text with related images
- Uploaded image analysis
- Image downloading
- Request performance metrics

### 3. Advanced Analytics

- Mean and median latency
- P95 and P99 latency
- Standard deviation
- Token efficiency
- Model performance comparison
- Correlation analysis
- Request throughput

### 4. Anomaly Detection

Uses the Isolation Forest algorithm to identify unusual patterns in LLM request metrics.

Input features:

- Input tokens
- Output tokens
- Response latency

### 5. Cost Forecasting

Uses Linear Regression to estimate future API expenditure based on historical hourly cost data.

Evaluation metrics:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- R-squared score

Forecast accuracy depends on the quantity and quality of historical data.

### 6. Monitoring and Alerts

- High latency alerts
- API failure alerts
- Excessive token consumption alerts
- Cost threshold alerts
- Machine learning anomaly alerts
- Persistent alert history

Alerts are evaluated while the monitoring dashboard is running.

### 7. System Health

- CPU utilization
- RAM utilization
- Disk utilization
- Database connectivity
- Gemini API connectivity
- Langfuse connectivity
- Apple MPS availability

## 📂 Project Structure

```text
LLM-Pulse/
├── app.py
├── analytics.py
├── anomaly_detection.py
├── forecasting.py
├── alerts.py
├── database.py
├── data_loader.py
├── generate_data.py
├── llm_api.py
├── image_api.py
├── local_image_api.py
├── image_search.py
├── logger.py
├── observability.py
├── migrate_data.py
├── styles.py
├── views/
│   ├── overview.py
│   ├── playground.py
│   ├── performance.py
│   ├── anomalies.py
│   ├── predictions.py
│   ├── monitoring.py
│   └── system_health.py
├── data/
│   └── llm_logs.csv
├── sql/
│   └── init.sql
├── .streamlit/
│   └── config.toml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-docker.txt
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

## ⚙️ Installation

### Create a virtual environment

```bash
python3 -m venv venv
```

Activate on macOS or Linux:

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment variables

```bash
cp .env.example .env
```

Configure the required Gemini, PostgreSQL and Langfuse credentials in the local `.env` file.

Never commit credentials to GitHub.

### Generate simulated data

```bash
python generate_data.py
```

### Run the application

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

## 🐳 Docker Deployment

Configure the Docker database password in `.env`.

```bash
docker compose up -d --build
```

Check container status:

```bash
docker compose ps
```

Open:

http://localhost:8502

Local Apple MPS image generation requires native macOS execution and is not supported inside the Linux Docker container.

## 🧠 Machine Learning Algorithms

### Isolation Forest

Detects abnormal request behavior using unsupervised machine learning.

### Linear Regression

Estimates future API costs from historical usage patterns.

### Statistical Analysis

Analyzes latency, token consumption, error rates, throughput and model performance.

## 🔒 Security and Privacy

- Environment-based credential management
- Parameterized database queries
- Private log files excluded from version control
- Predefined local image generation subjects
- Image safety filtering
- No prompt or response content stored in request metrics by default

## 📈 Future Enhancements

- Multi-provider LLM integration
- Cloud-compatible public demonstration
- Background alert processing
- Email notifications
- User authentication
- Role-based access control
- Advanced forecasting algorithms
- Kubernetes deployment
- CI/CD pipelines
- Automated testing

## ⚠️ Project Limitations

- Simulated data is synthetic.
- API costs are estimates.
- Gemini features depend on API availability and quota.
- Local image generation requires compatible hardware.
- Forecasting accuracy depends on historical data.
- Full integration testing is ongoing.

## 👨‍💻 Author

Developed as an AI, Data Science, Machine Learning and DevOps portfolio project.

## 🎯 Project Objective

To demonstrate how artificial intelligence, machine learning, predictive analytics and modern observability tools can be integrated to monitor and improve LLM-based applications.

## 🌐 Live Demo

[Launch LLM Pulse](https://llm-pulse-abhi.streamlit.app)
