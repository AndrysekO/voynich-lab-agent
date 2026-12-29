FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends g++ && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . .
RUN sh build.sh && pip install --no-cache-dir -e .
ENTRYPOINT ["voynich-lab"]
