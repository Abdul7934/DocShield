FROM python:3.11-slim

# Install system dependencies (Tesseract)
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .
ENV FLASK_APP=app/main.py
EXPOSE 5000

CMD ["python", "app/main.py"] 