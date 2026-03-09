import os
import sys
import re
import requests
import logging
from dotenv import load_dotenv
import tmdbsimple as tmdb
from pymongo import MongoClient

# ================= LOAD ENV =================
load_dotenv()
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
MONGO_URI = os.getenv("MONGO_URI")

if not TMDB_API_KEY or not MONGO_URI:
    raise ValueError("TMDB_API_KEY or MONGO_URI missing in .env")

tmdb.API_KEY = TMDB_API_KEY

# ================ LOGGING =================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ================= MONGODB =================
client = MongoClient(MONGO_URI)
db = client["movies_db"]
collection = db["movies"]
collection.create_index([("title", 1), ("release_date", 1)], unique=True)
collection.create_index("file_path", unique=True)

# ================= CONFIG =================
MOVIES_FOLDER = r"D:\Movies"  # your movie folder
POSTER_FOLDER = os.path.join(MOVIES_FOLDER, "posters")
BACKDROP_FOLDER = os.path.join(MOVIES_FOLDER, "backdrops")

os.makedirs(POSTER_FOLDER, exist_ok=True)
os.makedirs(BACKDROP_FOLDER, exist_ok=True)

# ================= HELPERS =================
def extract_title_from_filename(filename):
    name, _ = os.path.splitext(filename)
    name = name.replace(".", " ").replace("_", " ")
    name = re.sub(r'\d{3,4}p', '', name)
    name = re.sub(r'\b(19|20)\d{2}\b', '', name)
    junk = [
        r'\bWEB[- ]?DL\b', r'\bBluRay\b', r'\bBRRip\b',
        r'\bWEBRip\b', r'\bx265\b', r'\bx264\b',
        r'\bHEVC\b', r'\b10bit\b', r'\b\d+CH\b',
        r'\b\d+MB\b', r'\b\d+GB\b'
    ]
    for j in junk:
        name = re.sub(j, '', name, flags=re.IGNORECASE)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def download_image(url, folder, movie_title, prefix):
    if not url:
        return None

    try:
        ext = url.split('.')[-1]
        filename = f"{prefix}_{re.sub(r'[^A-Za-z0-9]+', '_', movie_title)}.{ext}"
        filepath = os.path.join(folder, filename)

        if os.path.exists(filepath):
            return filepath  # already downloaded

        resp = requests.get(url, timeout=10)

        if resp.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(resp.content)
            return filepath
        else:
            logging.warning(f"Failed to download image: {url}")
            return None

    except requests.exceptions.RequestException as e:
        logging.error(f"Network error downloading image: {e}")
        return None

    except Exception as e:
        logging.error(f"Unexpected error downloading image: {e}")
        return None

def fetch_movie_data(title):
    try:
        search = tmdb.Search()
        response = search.movie(query=title)

        results = response.get("results", [])
        if not results:
            logging.warning(f"No TMDb result for: {title}")
            return None

        movie = results[0]

        details = tmdb.Movies(movie["id"])
        info = details.info()

        poster_path = info.get("poster_path")
        backdrop_path = info.get("backdrop_path")

        poster_local = None
        backdrop_local = None

        if poster_path:
            poster_local = download_image(
                f"https://image.tmdb.org/t/p/w500{poster_path}",
                POSTER_FOLDER,
                title,
                "poster"
            )

        if backdrop_path:
            backdrop_local = download_image(
                f"https://image.tmdb.org/t/p/w780{backdrop_path}",
                BACKDROP_FOLDER,
                title,
                "backdrop"
            )

        return {
            "title": info.get("title"),
            "original_title": info.get("original_title"),
            "overview": info.get("overview"),
            "rating": info.get("vote_average"),
            "release_date": info.get("release_date"),
            "genres": [g["name"] for g in info.get("genres", [])],
            "runtime": info.get("runtime"),
            "poster_path": poster_local,
            "backdrop_path": backdrop_local,
            "tmdb_id": movie["id"]
        }

    except requests.exceptions.RequestException as e:
        logging.error(f"Network error contacting TMDb: {e}")
        return None

    except Exception as e:
        logging.error(f"Unexpected TMDb error for {title}: {e}")
        return None
    
# ================= MAIN =================
def process_movies():
    for filename in os.listdir(MOVIES_FOLDER):

        try:
            if not filename.lower().endswith((".mkv", ".mp4", ".avi")):
                continue

            file_path = os.path.join(MOVIES_FOLDER, filename)

            if not os.path.exists(file_path):
                logging.warning(f"File missing: {file_path}")
                continue

            file_size_mb = round(os.path.getsize(file_path) / (1024 * 1024), 2)
            title = extract_title_from_filename(filename)

            existing = collection.find_one({"file_path": file_path})
            if existing:
                logging.info(f"Already stored: {filename}")
                continue

            logging.info(f"Searching TMDb for: {title}")
            movie_data = fetch_movie_data(title)

            if not movie_data:
                continue

            movie_data.update({
                "file_name": filename,
                "file_path": file_path,
                "file_size_mb": file_size_mb
            })

            collection.insert_one(movie_data)
            logging.info(f"Stored: {movie_data['title']}")

        except Exception as e:
            logging.error(f"Fatal error processing {filename}: {e}")
            continue
        sys.exit(0)

if __name__ == "__main__":
    process_movies()