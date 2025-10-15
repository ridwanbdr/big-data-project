import requests
from datetime import datetime

def fetch_tweets(query, count=10):
    """
    Fetch tweets dari Twitter API via RapidAPI.
    
    Args:
        query: Search keyword
        count: Jumlah tweet yang diambil
        
    Returns:
        list: List of tweet dictionaries
    """
    url = "https://twitter241.p.rapidapi.com/search-v2"
    querystring = {"type": "Top", "count": str(count), "query": query}
    headers = {
        "x-rapidapi-key": "8b8d797f29msh1c5aaff52337b0cp1eb3c0jsn273422183855",
        "x-rapidapi-host": "twitter241.p.rapidapi.com"
    }

    print(f"[TWITTER] Fetching tweets with query: '{query}', count: {count}")

    try:
        response = requests.get(url, headers=headers, params=querystring, timeout=30)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        print(f"[TWITTER] ❌ Error fetching data: {e}")
        return []

    tweets = []
    
    try:
        entries = data.get("result", {}).get("timeline", {}).get("instructions", [])[0].get("entries", [])
    except (IndexError, KeyError) as e:
        print(f"[TWITTER] ⚠️ Unexpected response structure: {e}")
        return []

    for idx, entry in enumerate(entries, 1):
        try:
            content = entry.get("content", {})
            if content.get("__typename") != "TimelineTimelineItem":
                continue

            tweet_data = (
                content.get("itemContent", {})
                .get("tweet_results", {})
                .get("result", {})
            )
            
            legacy = tweet_data.get("legacy", {})
            user_result = tweet_data.get("core", {}).get("user_results", {}).get("result", {})

            if not legacy or not user_result:
                continue

            # Parse timestamp
            try:
                created_at = legacy.get("created_at", "")
                ts = datetime.strptime(created_at, "%a %b %d %H:%M:%S %z %Y").isoformat()
            except Exception:
                ts = datetime.utcnow().isoformat()

            # Get username
            username = user_result.get("legacy", {}).get("screen_name", "unknown")
            tweet_id = tweet_data.get("rest_id", "0")

            # Build tweet object
            tweet_json = {
                "src": "twitter",
                "fmt": "json",
                "ts": ts,
                "text": legacy.get("full_text") or legacy.get("text", ""),
                "kv": {
                    "url": f"https://x.com/{username}/status/{tweet_id}",
                    "likes": legacy.get("favorite_count", 0),
                    "shares": legacy.get("quote_count", 0),
                    "retweets": legacy.get("retweet_count", 0),
                    "author": username,
                }
            }

            tweets.append(tweet_json)

        except Exception as e:
            print(f"[TWITTER] ⚠️ Error parsing tweet #{idx}: {e}")
            continue

    print(f"[TWITTER] ✅ Berhasil fetch {len(tweets)} tweets")
    return tweets


# Test function (akan di-comment saat production)
if __name__ == "__main__":
    result = fetch_tweets("AI", count=5)
    print(f"\n=== TEST RESULT ===")
    print(f"Total tweets: {len(result)}")
    if result:
        print(f"Sample tweet pertama: {result[0]}")