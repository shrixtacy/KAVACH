FROM python:3.12-slim

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends openssl ca-certificates && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --shell /bin/bash kavach

COPY libs/ /app/libs/
COPY apps/worker/ /app/apps/worker/

RUN pip install --no-cache-dir \
    /app/libs/kavach-core \
    /app/libs/kavach-policy \
    /app/libs/kavach-scoring \
    /app/libs/kavach-scanners \
    /app/libs/kavach-agents \
    /app/apps/worker

USER kavach
CMD ["arq", "kavach_worker.main.WorkerSettings"]
