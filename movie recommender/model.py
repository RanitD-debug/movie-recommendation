# model.py
import os
import ast
import pandas as pd
from difflib import get_close_matches
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MOVIES_CSV  = os.path.join(BASE_DIR, "tmdb_5000_movies.csv")
CREDITS_CSV = os.path.join(BASE_DIR, "tmdb_5000_credits.csv")


movies = pd.read_csv(MOVIES_CSV)
credits = pd.read_csv(CREDITS_CSV)
df = movies.merge(
    credits[["movie_id", "title", "cast", "crew"]],
    on="title",
    how="inner"
)

# keep useful columns (note: poster_path, release_date, vote_average come from movies)
df = df[[
    "movie_id", "title", "overview", "genres", "keywords", "cast", "crew",
    "poster_path", "release_date", "vote_average"
]]
df.dropna(subset=["overview", "genres", "keywords", "cast", "crew", "title"], inplace=True)

def parse_names(s):
    try:
        return [x["name"] for x in ast.literal_eval(s)]
    except Exception:
        return []

def parse_top_cast(s, k=3):
    try:
        L = ast.literal_eval(s)
        return [x["name"] for x in L[:k]]
    except Exception:
        return []

def parse_director(s):
    try:
        for x in ast.literal_eval(s):
            if x.get("job") == "Director":
                return [x.get("name")]
    except Exception:
        pass
    return []

df["genres"]   = df["genres"].apply(parse_names)
df["keywords"] = df["keywords"].apply(parse_names)
df["cast"]     = df["cast"].apply(parse_top_cast)
df["crew"]     = df["crew"].apply(parse_director)
df["overview"] = df["overview"].apply(lambda x: x.split())

# normalize tokens
for col in ["genres", "keywords", "cast", "crew", "overview"]:
    df[col] = df[col].apply(lambda L: [t.replace(" ", "").lower() for t in L])

# tags
df["tags"] = df["overview"] + df["genres"] + df["keywords"] + df["cast"] + df["crew"]

# compact table for modeling + metadata
tab = df[["movie_id", "title", "tags", "poster_path", "release_date", "vote_average"]].copy()
tab["tags"] = tab["tags"].apply(lambda L: " ".join(L))
tab.reset_index(drop=True, inplace=True)

# vectorize & similarity
cv = CountVectorizer(max_features=5000, stop_words="english")
vectors = cv.fit_transform(tab["tags"]).toarray()
similarity = cosine_similarity(vectors)

def _closest_title(query: str):
    titles = tab["title"].str.lower().tolist()
    m = get_close_matches((query or "").lower().strip(), titles, n=1, cutoff=0.4)
    return m[0] if m else None

def _poster_url(path: str | None) -> str:
    return f"https://image.tmdb.org/t/p/w342{path}" if isinstance(path, str) and path else "https://via.placeholder.com/342x513?text=No+Image"

def recommend_details(query: str, topk: int = 10):
    """
    returns list of dicts:
    { movie_id, title, year, rating, poster }
    """
    match = _closest_title(query)
    if not match:
        return []
    idx = tab[tab["title"].str.lower() == match].index[0]
    sims = similarity[idx]
    rec_idx = sorted(list(enumerate(sims)), key=lambda x: x[1], reverse=True)[1: topk+1]

    out = []
    for i, _ in rec_idx:
        row = tab.iloc[i]
        year = ""
        if isinstance(row["release_date"], str) and len(row["release_date"]) >= 4:
            year = row["release_date"][:4]
        rating = None
        try:
            rating = round(float(row["vote_average"]), 1)
        except Exception:
            rating = None
        out.append({
            "movie_id": int(row["movie_id"]),
            "title": row["title"],
            "year": year,
            "rating": rating,
            "poster": _poster_url(row["poster_path"]),
        })
    return out
