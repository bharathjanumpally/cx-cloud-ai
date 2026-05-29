FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md /app/
COPY cx_cloud_ai /app/cx_cloud_ai
COPY examples /app/examples

RUN pip install --no-cache-dir -e ".[demo]"

EXPOSE 8000
CMD ["uvicorn", "examples.fastapi_demo.main:app", "--host", "0.0.0.0", "--port", "8000"]
