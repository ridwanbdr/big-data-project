from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from pymongo import MongoClient
from fetch_twitter import fetch_tweets
from crawl_kompas import crawl_kompas

# MongoDB Configuration (FIXED: konsisten dengan docker-compose)
MONGO_URI = "mongodb://mongodb:27017"
DB_NAME = "social_data"

def store_to_mongodb(data, collection_name):
    """
    Simpan data ke MongoDB collection.
    
    Args:
        data: List of dictionaries
        collection_name: Nama collection MongoDB
    """
    if not data:
        print(f"[MONGODB] ⚠️ Tidak ada data untuk disimpan ke {collection_name}")
        return
    
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        # Test connection
        client.admin.command('ping')
        
        db = client[DB_NAME]
        collection = db[collection_name]
        
        result = collection.insert_many(data)
        print(f"[MONGODB] ✅ {len(result.inserted_ids)} records inserted into '{collection_name}'")
        
        client.close()
    except Exception as e:
        print(f"[MONGODB] ❌ Error menyimpan ke {collection_name}: {e}")
        raise

def fetch_twitter_task():
    """
    Task untuk fetch Twitter data dan simpan ke MongoDB.
    """
    print("=" * 50)
    print("[TASK] Starting fetch_twitter_task")
    print("=" * 50)
    
    try:
        tweets = fetch_tweets("timnas", count=15)
        
        if tweets:
            store_to_mongodb(tweets, "football_news_data")
            print(f"[TASK] ✅ Twitter task completed: {len(tweets)} tweets")
        else:
            print("[TASK] ⚠️ No tweets fetched")
    except Exception as e:
        print(f"[TASK] ❌ Error in fetch_twitter_task: {e}")
        raise

def crawl_kompas_task():
    """
    Task untuk crawl Kompas news dan simpan ke MongoDB.
    """
    print("=" * 50)
    print("[TASK] Starting crawl_kompas_task")
    print("=" * 50)
    
    try:
        articles = crawl_kompas()
        
        if articles:
            store_to_mongodb(articles, "football_news_data")
            print(f"[TASK] ✅ Kompas task completed: {len(articles)} articles")
        else:
            print("[TASK] ⚠️ No articles scraped")
    except Exception as e:
        print(f"[TASK] ❌ Error in crawl_kompas_task: {e}")
        raise

# DAG Default Arguments
default_args = {
    "owner": "ridwan",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=3),
}

# DAG Definition
with DAG(
    dag_id="social_media_pipeline",
    default_args=default_args,
    description="Pipeline: Fetch Twitter + Crawl Kompas → MongoDB",
    schedule_interval="@daily",  # Run setiap hari pukul 00:00 UTC
    start_date=datetime(2025, 10, 13),
    catchup=False,
    tags=["twitter", "kompas", "mongodb", "data-collection"],
) as dag:

    # Task 1: Fetch Twitter
    twitter_task = PythonOperator(
        task_id="fetch_twitter_data",
        python_callable=fetch_twitter_task,
    )

    # Task 2: Crawl Kompas
    kompas_task = PythonOperator(
        task_id="crawl_kompas_news",
        python_callable=crawl_kompas_task,
    )

    # Task Dependency: Twitter → Kompas (sequential execution)
    twitter_task >> kompas_task