# Big Data Collection Pipeline

## 📋 Overview
Proyek ini mengumpulkan data secara otomatis dari:
- **Twitter API** (via RapidAPI) - Tweets tentang topik tertentu
- **Kompas News Website** (Web Scraping) - Artikel berita olahraga

Data disimpan ke **MongoDB** dan dijadwalkan menggunakan **Apache Airflow**.

---

## 🏗️ Arsitektur

```
┌─────────────────┐         ┌─────────────────┐
│  Twitter API    │         │  Kompas.com     │
│  (RapidAPI)     │         │  (Web Scraping) │
└────────┬────────┘         └────────┬────────┘
         │                           │
         └───────────┬───────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  Apache Airflow       │
         │  (Orchestration)      │
         │  - Scheduler          │
         │  - Task Management    │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  MongoDB              │
         │  Database: social_data│
         │  - twitter_posts      │
         │  - kompas_articles    │
         └───────────────────────┘
```

---

## 📁 Struktur Folder

```
big-data-project1/
├── docker-compose.yaml         # Docker services configuration
├── requirements.txt             # Python dependencies
├── README.md                    # Dokumentasi ini
├── .env.example                 # Template environment variables
├── .env                         # Environment variables (gitignored)
├── dags/
│   ├── data_pipeline.py         # DAG utama Airflow
│   ├── fetch_twitter.py         # Script fetch Twitter data
│   └── crawl_kompas.py          # Script scraping Kompas
├── mongo_data/                  # MongoDB persistent storage
└── airflow_data/                # Airflow metadata storage
```

---

## 🚀 Cara Menjalankan

### 1. Prerequisites
- Docker & Docker Compose terinstall
- RapidAPI key untuk Twitter API

### 2. Setup Environment
```bash
# Clone repository
git clone <repo-url>
cd big-data-project1

# Buat file .env dari template
cp .env.example .env

# Edit .env dan isi RAPIDAPI_KEY Anda
nano .env
```

### 3. Jalankan Services
```bash
# Build dan start containers
docker compose up -d --build

# Cek status containers
docker compose ps

# Lihat logs
docker compose logs -f airflow
```

### 4. Akses Airflow Webserver
- URL: http://localhost:8080
- Username: `admin`
- Password: `admin`

### 5. Trigger DAG Manual (Opsional)
Di Airflow UI:
1. Cari DAG: `social_media_pipeline`
2. Toggle ON
3. Klik tombol ▶️ untuk manual trigger

---

## 📊 MongoDB Collections

### Collection: `twitter_posts`
```json
{
  "source_id": "1234567890",
  "ts": "2025-10-13T10:30:00+00:00",
  "text": "AI is transforming industries...",
  "kv": {
    "likes": 150,
    "shares": 20,
    "retweets": 45,
    "author": "username",
    "url": "https://x.com/username/status/1234567890"
  },
  "entities": {
    "hashtags": ["AI", "MachineLearning"],
    "mentions": ["@user1", "@user2"]
  },
  "fetched_at": "2025-10-13T10:35:00Z"
}
```

### Collection: `kompas_articles`
```json
{
  "judul": "Judul Artikel",
  "link": "https://bola.kompas.com/...",
  "tanggal": "13/10/2025, 10:30 WIB",
  "subtitle": "Deskripsi singkat artikel",
  "foto": "https://asset.kompas.com/.../image.jpg",
  "scraped_at": "2025-10-13T10:35:00Z"
}
```

---

## 🔧 Troubleshooting

### Container tidak bisa connect ke MongoDB
```bash
# Cek apakah MongoDB running
docker compose ps

# Restart services
docker compose restart

# Cek network
docker network ls
```

### Airflow tidak bisa install dependencies
```bash
# Masuk ke container
docker exec -it airflow bash

# Install manual
pip install -r /requirements.txt
```

### DAG tidak muncul di Airflow UI
```bash
# Cek logs
docker compose logs airflow

# Cek syntax DAG
docker exec -it airflow python /opt/airflow/dags/data_pipeline.py
```

### Twitter API rate limit
- Free tier RapidAPI punya limit request
- Cek quota di dashboard RapidAPI
- Kurangi `count` parameter di `fetch_tweets()`

---

## 📝 Konfigurasi

### Ubah Schedule DAG
Edit `dags/data_pipeline.py`:
```python
schedule_interval="@daily",      # Setiap hari
# schedule_interval="@hourly",   # Setiap jam
# schedule_interval="0 */6 * * *", # Setiap 6 jam
```

### Ubah Query Twitter
Edit `dags/data_pipeline.py`:
```python
tweets = fetch_tweets("AI", count=15)  # Ganti "AI" dengan keyword lain
```

### Ubah Target Date Kompas
Edit `dags/crawl_kompas.py`:
```python
articles = crawl_kompas(target_date="2025-10-12")  # Specific date
```

---

## 🛑 Stop Services

```bash
# Stop semua containers
docker compose down

# Stop dan hapus volumes (HATI-HATI: Data MongoDB akan hilang!)
docker compose down -v
```

---

## 📌 Fitur yang Sudah Diperbaiki

✅ **Konsistensi nama container** MongoDB (`mongodb`)  
✅ **Function name matching** antara import dan definisi  
✅ **Return data** dari scraping functions  
✅ **Proper error handling** dengan try-catch  
✅ **MongoDB connection** dengan ping test  
✅ **Airflow user creation** otomatis  
✅ **Logging informatif** di setiap step  
✅ **Network isolation** dengan Docker bridge  
✅ **Timestamp tracking** untuk setiap data  

---

## 📈 Monitoring

### Query MongoDB dari Terminal
```bash
# Masuk ke MongoDB container
docker exec -it mongodb mongosh

# Di dalam mongosh:
use social_data
db.twitter_posts.countDocuments()
db.kompas_articles.find().limit(5)
```

### Lihat Airflow Task Logs
1. Buka Airflow UI: http://localhost:8080
2. Klik DAG `social_media_pipeline`
3. Klik task yang ingin dilihat
4. Klik tab "Logs"

---

## 🔐 Security Notes

⚠️ **JANGAN commit file `.env` ke repository!**  
⚠️ **Ganti password Airflow default untuk production**  
⚠️ **Simpan RapidAPI key dengan aman**  

---

## 📧 Support

Jika ada masalah, cek:
1. Docker logs: `docker compose logs`
2. Airflow task logs di UI
3. MongoDB connection: `docker exec -it mongodb mongosh`

---

## 📄 License

MIT License - Feel free to use for learning purposes.

---

**Last Updated:** October 2025  
**Version:** 2.0 (Fixed)