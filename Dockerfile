FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# Install system dependencies for WeasyPrint and other tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    libcairo2-dev \
    libpango1.0-dev \
    libgdk-pixbuf2.0-dev \
    libffi-dev \
    shared-mime-info \
    fonts-liberation \
    fonts-dejavu \
    fonts-noto \
    fonts-noto-cjk \
    curl \
    gettext \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN groupadd -r oficiodigital && \
    useradd -r -g oficiodigital -d /home/oficiodigital -s /bin/bash -m oficiodigital

# Set work directory
WORKDIR /app

# Copy requirements and install dependencies
COPY --chown=oficiodigital:oficiodigital requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY --chown=oficiodigital:oficiodigital . .

# Change to non-root user
USER oficiodigital

# Expose the port
EXPOSE 8000

# Run the application
CMD ["gunicorn", "oficiodigital.asgi:application", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000"]
