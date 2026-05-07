FROM python:3.11-slim

# Dependencias del sistema para compilar CycloneDDS C library
RUN apt-get update && apt-get install -y --no-install-recommends \
    cmake \
    gcc \
    g++ \
    make \
    git \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Compilar e instalar CycloneDDS C library (versión compatible con cyclonedds-python 0.10.2)
RUN git clone --depth 1 --branch 0.10.2 https://github.com/eclipse-cyclonedds/cyclonedds.git /tmp/cyclonedds && \
    cmake -S /tmp/cyclonedds -B /tmp/cyclonedds/build -DCMAKE_INSTALL_PREFIX=/usr/local && \
    cmake --build /tmp/cyclonedds/build --target install -j$(nproc) && \
    rm -rf /tmp/cyclonedds

ENV CYCLONEDDS_HOME=/usr/local

WORKDIR /app

COPY unitree_robot_api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY unitree_robot_api/unitree_sdk2_python/ /sdk
RUN pip install --no-cache-dir -e /sdk

COPY unitree_robot_api/app/ ./app/

ENV LOG_LEVEL=INFO
CMD uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level ${LOG_LEVEL}
