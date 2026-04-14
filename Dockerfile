# Start with the official Airflow image
FROM apache/airflow:2.7.1-python3.10

# 1. Switch to root temporarily to fix any folder permissions
# USER root
# RUN mkdir -p /opt/airflow/scripts && chown -R airflow: /opt/airflow/scripts
# 2. COPY the file from your Mac (the 'context') into the container
# This puts the file at /requirements.txt inside the image
COPY requirements.txt /requirements.txt

# Switch to the airflow user (not root) to install packages
USER airflow

# Install your tools permanently into this image
RUN pip install -r /requirements.txt

