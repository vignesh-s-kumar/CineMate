import pandas as pd

REQUIRED_COLUMNS = ["movie_id", "title", "language", "genres", "year", "rating", "plot"]

class DatasetError(ValueError):
    """Raised when the movie catalogue is invalid."""

def load_movies(source):
    """Load and validate a CSV path or file-like object."""
    try:
        df = pd.read_csv(source)
    except Exception as exc:
        raise DatasetError(f"Could not read CSV: {exc}") from exc
    return validate_movies(df)

def validate_movies(df):
    if df is None or df.empty:
        raise DatasetError("The CSV is empty. Please upload a catalogue containing movies.")
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DatasetError("Missing required columns: " + ", ".join(missing))
    df = df[REQUIRED_COLUMNS].copy()
    for col in ["movie_id", "title", "language", "genres", "plot"]:
        df[col] = df[col].fillna("").astype(str).str.strip()
    if (df[["movie_id", "title", "language", "genres"]] == "").any().any():
        raise DatasetError("Movie ID, title, language and genres cannot be blank.")
    if df["movie_id"].duplicated().any():
        raise DatasetError("Duplicate movie_id values found. Each movie must have a unique ID.")
    if df["title"].str.casefold().duplicated().any():
        raise DatasetError("Duplicate movie titles found. Please remove duplicates.")
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    if df["year"].isna().any() or not df["year"].between(1888, 2100).all():
        raise DatasetError("Release years must be valid numbers between 1888 and 2100.")
    if df["rating"].isna().any() or not df["rating"].between(0, 10).all():
        raise DatasetError("Ratings must be numeric values between 0 and 10.")
    df["year"] = df["year"].astype(int)
    df["genres"] = df["genres"].str.replace(";", "|", regex=False)
    return df.reset_index(drop=True)
