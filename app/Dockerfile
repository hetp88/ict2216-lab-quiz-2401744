FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py 100k-most-used-passwords-NCSC.txt ./
COPY static/ ./static/
COPY templates/ ./templates/
RUN adduser --disabled-password --gecos '' appuser && chown -R appuser /app
USER appuser
CMD ["python", "app.py"]
