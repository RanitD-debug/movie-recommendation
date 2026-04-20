from flask import Flask, request, jsonify, render_template
import pandas as pd
import re

app = Flask(__name__)

movies = pd.read_csv("imdb_top_1000.csv")
movies['Genre'] = movies['Genre'].fillna('')

def get_hd_imdb_poster(poster_link):
    """
    Convert IMDb thumbnail URL to HD poster URL.
    Removes size suffixes to fetch high-res image.
    """
    if isinstance(poster_link, str) and poster_link.strip():
        # Remove _SX###, _SY###, or _V1_XXX parts, keep _V1_ to access full image
        hd_link = re.sub(r"\._V1_.*\.jpg", "._V1_.jpg", poster_link)
        return hd_link
    return "https://via.placeholder.com/342x513?text=No+Image"

# ===== Routes =====
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/popular")
def popular():
    top = movies.sort_values("IMDB_Rating", ascending=False).head(10).copy()
    top["Poster_Link"] = top["Poster_Link"].apply(get_hd_imdb_poster)
    return jsonify(top.to_dict(orient="records"))

@app.route("/search", methods=["POST"])
def search():
    data = request.get_json()
    query = data.get("title", "").lower()
    if not query:
        return jsonify([])
    filtered = movies[movies["Series_Title"].str.lower().str.contains(query)]
    filtered = filtered.sort_values("IMDB_Rating", ascending=False).head(10).copy()
    filtered["Poster_Link"] = filtered["Poster_Link"].apply(get_hd_imdb_poster)
    return jsonify(filtered.to_dict(orient="records"))

@app.route("/genre", methods=["POST"])
def genre():
    data = request.get_json()
    genre_query = data.get("genre", "").strip().lower()

    # Filter movies where any genre matches exactly (case-insensitive)
    def match_genre(genres_str):
        genres = [g.strip().lower() for g in genres_str.split(',')]
        return genre_query in genres

    filtered = movies[movies["Genre"].apply(match_genre)]
    filtered = filtered.sort_values("IMDB_Rating", ascending=False).head(10).copy()
    filtered["Poster_Link"] = filtered["Poster_Link"].apply(get_hd_imdb_poster)
    return jsonify(filtered.to_dict(orient="records"))

if __name__ == "__main__":
    app.run(debug=True)
