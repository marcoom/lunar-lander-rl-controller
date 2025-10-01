# Use Python 3.10 slim image for smaller size
FROM python:3.10-slim

# Install system dependencies for Box2D, pygame, and X11
RUN apt-get update && apt-get install -y \
    swig \
    build-essential \
    libsdl2-dev \
    libsdl2-image-dev \
    libsdl2-mixer-dev \
    libsdl2-ttf-dev \
    libfreetype6-dev \
    libportmidi-dev \
    libjpeg-dev \
    python3-dev \
    libx11-6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files and pre-trained model
COPY app.py .
COPY models/ models/

# Set environment variables for display
ENV DISPLAY=:0

# Run the application
CMD ["python", "app.py"]
