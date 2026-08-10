FROM python:3.11-slim

# Prevent Python from writing pyc files and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt-get/lists/*

# Install uv for fast dependency resolution
RUN pip install --no-cache-dir uv

# Install Python packages using uv BEFORE copying code to leverage Docker cache
RUN uv pip install --system google-adk duckdb pandas python-dotenv streamlit

# Copy project files
COPY meridian_data ./meridian_data
COPY src ./src
COPY evals ./evals
COPY traces ./traces
COPY .env* ./

# Expose Streamlit port
EXPOSE 8501

# Healthcheck for container status
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Command to run Streamlit app
CMD ["streamlit", "run", "src/ui/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
