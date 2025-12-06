# Gunakan Python 3.9 Slim
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Agar log Python muncul real-time di terminal Docker (PENTING untuk Debugging)
ENV PYTHONUNBUFFERED=1

# Install dependensi sistem + tzdata (untuk Timezone)
RUN apt-get update && apt-get install -y \
    pkg-config \
    default-libmysqlclient-dev \
    build-essential \
    tzdata \ 
    && rm -rf /var/lib/apt/lists/*

# Salin requirements dan install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode project
COPY . .

# Expose port (Dokumentasi)
EXPOSE 5000

# Jalankan aplikasi
CMD ["python", "app.py"]