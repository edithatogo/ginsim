FROM python:3.15-slim@sha256:614f36057c9e5cc2d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f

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
