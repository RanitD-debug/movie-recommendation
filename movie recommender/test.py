import pandas as pd

# Load your IMDb dataset
movies = pd.read_csv("imdb_top_1000.csv")

# Print all column names
print("Columns in the dataset:")
print(movies.columns.tolist())
