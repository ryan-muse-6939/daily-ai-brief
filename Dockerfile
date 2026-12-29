FROM python:3.12-alpine
WORKDIR /app
COPY app.py index.html ./
CMD ["python", "app.py"]




