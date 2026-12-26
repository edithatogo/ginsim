# Check the new interpreter without changing the default runtime.
FROM python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a AS python315
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends build-essential git \
    && rm -rf /var/lib/apt/lists/*
COPY pyproject.toml uv.lock ./
# The locked uv build installs CMake in the isolated dm-tree build environment.
RUN pip install --no-cache-dir uv==0.13.17 \
    && uv venv --seed \
    && uv sync --locked --all-extras --inexact --no-cache
ENV PATH="/app/.venv/bin:$PATH" JAX_PLATFORMS=cpu PYTHONPATH=/app/src
COPY src/ src/

# Keep the default image on the documented Python 3.11 line.
FROM python:3.11-slim@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d

# Set JAX platform (cpu or cuda)
ENV JAX_PLATFORMS=cpu
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    git-lfs \
    && rm -rf /var/lib/apt/lists/* \
    && git lfs install

# Copy and install Python dependencies
COPY pyproject.toml .
RUN pip install --no-cache-dir -e ".[dev,workflow]"

# Copy source code
COPY src/ src/
COPY scripts/ scripts/
COPY configs/ configs/
COPY Snakefile .

# Set working directory
WORKDIR /app

# Create outputs directory
RUN mkdir -p outputs

# Default command
CMD ["snakemake", "--cores", "all"]
