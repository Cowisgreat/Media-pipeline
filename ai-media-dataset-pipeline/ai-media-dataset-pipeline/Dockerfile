# ──────────────────────────────────────────────────────────
# AI Media Dataset Pipeline - Docker Build
# ──────────────────────────────────────────────────────────
# Multi-stage build for minimal production image
#
# Usage:
#   docker build -t ai-media-pipeline .
#   docker run -v $(pwd)/output:/app/output ai-media-pipeline
#   docker run -v $(pwd)/output:/app/output ai-media-pipeline --config configs/production_audio.yaml --output output/

# ── Stage 1: Builder ─────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ── Stage 2: Production ──────────────────────────────────
FROM python:3.11-slim

LABEL maintainer="AI Media Dataset Pipeline"
LABEL description="Synthetic multimodal dataset generation for AI training"
LABEL version="1.0.0"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Copy installed Python packages from builder
COPY --from=builder /install /usr/local

# Copy application code
COPY . .

# Create output directory
RUN mkdir -p /app/output

# Health check
HEALTHCHECK --interval=30s --timeout=5s --retries=1 \
    CMD python -c "import src; print('OK')" || exit 1

# Default entrypoint: generate dataset
ENTRYPOINT ["python", "-m", "src.generate"]
CMD ["--config", "configs/sample_config.yaml", "--output", "output/"]
