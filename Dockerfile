# Web link for the judges (Hugging Face Space, Docker SDK, port 7860)
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libegl1 libgomp1 libusb-1.0-0 libx11-6 libidn2-0 libxext6 libxrender1 libsm6 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt requirements-web.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-web.txt
COPY . .
RUN useradd -m -u 1000 user && mkdir -p /app/runs_web && chown -R user /app
USER user
EXPOSE 7860
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
