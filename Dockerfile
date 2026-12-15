FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt constraints-tested.txt ./
RUN pip install --no-cache-dir -c constraints-tested.txt -r requirements.txt
COPY app app
COPY web web
RUN mkdir -p data artifacts
EXPOSE 8108
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8108"]
