# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

# Set timezone to UTC
ENV TZ=UTC

# Install system dependencies (cron, tzdata)
RUN apt-get update && apt-get install -y \
    cron \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# Configure timezone
RUN ln -fs /usr/share/zoneinfo/UTC /etc/localtime && \
    dpkg-reconfigure -f noninteractive tzdata

WORKDIR /app

# Copy python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Ensure scripts in .local are usable
ENV PATH=/root/.local/bin:$PATH

# Copy application code
COPY app ./app
COPY scripts ./scripts
COPY student_private.pem .
COPY student_public.pem .
# We accept that instructor key might be mounted or copied if present
# COPY instructor_public.pem . 

# Setup Cron
COPY cron/2fa-cron /etc/cron.d/2fa-cron
RUN chmod 0644 /etc/cron.d/2fa-cron && \
    crontab /etc/cron.d/2fa-cron

# Create volume mount points and set permissions
RUN mkdir -p /data /cron && \
    chmod 755 /data /cron

# Expose API port
EXPOSE 8080

# Start cron and API
# Using a shell script to start both
RUN echo '#!/bin/sh\nservice cron start\nuvicorn app.main:app --host 0.0.0.0 --port 8080' > /start.sh && \
    chmod +x /start.sh

CMD ["/start.sh"]
