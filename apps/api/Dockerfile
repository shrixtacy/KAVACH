FROM python:3.12-slim

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends openssl ca-certificates && rm -rf /var/lib/apt/lists/*

COPY libs/ /app/libs/
COPY apps/api/ /app/apps/api/

RUN pip install --no-cache-dir \
    /app/libs/kavach-core \
    /app/libs/kavach-policy \
    /app/libs/kavach-cbom \
    /app/libs/kavach-scoring \
    /app/libs/kavach-scanners \
    /app/libs/kavach-remediation \
    /app/libs/kavach-reporting \
    /app/apps/api

EXPOSE 8000
CMD ["uvicorn", "kavach_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
