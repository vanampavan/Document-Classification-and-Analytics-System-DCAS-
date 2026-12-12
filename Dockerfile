FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /app/instance/uploads
EXPOSE 5000
CMD ["gunicorn","--workers","1","--threads","4","--timeout","120","--bind","0.0.0.0:5000","run:app"]
