# Finding: end-of-life base image with many OS-package CVEs.
FROM docker.io/library/python:3.8-slim-buster

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

# OpenShift runs as an arbitrary UID; give group 0 access.
RUN chgrp -R 0 /app && chmod -R g=u /app

# Debug-mode PIN generation looks up the username; arbitrary UIDs have none.
ENV USER=app HOME=/app

EXPOSE 8080
CMD ["python", "app.py"]
