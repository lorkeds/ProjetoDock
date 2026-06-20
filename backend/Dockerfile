FROM python:3.10-slim
WORKDIR /app
RUN pip install flask flask-cors mysql-connector-python
COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]