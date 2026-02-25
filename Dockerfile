# Use Python:3.11 base image
FROM python:3.11-slim

# Set the working directory
WORKDIR /app

# Install OS dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libgl1-mesa-glx \
    libglib2.0-0 \
    poppler-utils \
    libmagic1 \
    build-essential \
    libheif-dev \
    libtiff-dev \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean # Clean up apt cache

# Copy requirements.txt and install Python dependencies
RUN pip install --upgrade pip
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your application code and model
COPY main.py .
COPY model/ ./model/

# Set environment variables
ENV INPUT_FOLDER="/app/data"
ENV MODEL_PATH="/app/model/best.pt"
ENV OUTPUT_FILE="final_subscriptions_list.csv"

# Ensure that the input and output directories exist
RUN mkdir -p /app/data /app/output

# Command to run the script
CMD ["python", "main.py"]