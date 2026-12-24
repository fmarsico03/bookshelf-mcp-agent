FROM python:3.13-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY database/ database/
COPY mcp_server/ mcp_server/
COPY agent/ agent/

CMD ["python", "-m", "mcp_server.server"]
