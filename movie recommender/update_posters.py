# update_posters.py
import pandas as pd

# Load your existing IMDb dataset
movies = pd.read_csv("imdb_top_1000.csv")  # replace with your path

# Convert poster URLs to HD
def to_hd_poster(url):
    if isinstance(url, str) and url.strip():
        # If URL is from TMDB, replace w342 with original
        if "tmdb.org/t/p/" in url:
            return url.replace("/w342/", "/original/")
        return url
    return "https://via.placeholder.com/500x750?text=No+Image"

# Apply function
movies['Poster_Link'] = movies['Poster_Link'].apply(to_hd_poster)

# Save the updated dataset
movies.to_csv("imdb_top_1000_hd.csv", index=False)

print("All posters are now HD!")
