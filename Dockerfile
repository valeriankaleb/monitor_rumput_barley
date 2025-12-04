# Gunakan Python 3.9
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install dependensi sistem yang dibutuhkan (untuk MySQL dan Numpy)
RUN apt-get update && apt-get install -y \
    pkg-config \
    default-libmysqlclient-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Salin requirements dan install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode project ke dalam container
COPY . .

# Expose port Flask default
EXPOSE 5000

# Jalankan aplikasi
CMD ["python", "app.py"]