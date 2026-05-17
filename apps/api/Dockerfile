FROM python:3.12-slim

WORKDIR /app
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api/paperbloom_api ./paperbloom_api
COPY web ./web

EXPOSE 8000
CMD ["uvicorn", "paperbloom_api.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
