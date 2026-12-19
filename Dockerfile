FROM python:3.11-slim@sha256:d53230baf257e695b3d3096b8bfe47bb24ebde171eb74b9d3c5164cf017849cf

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
