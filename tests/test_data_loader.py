import pandas as pd
import pytest
from src.data_loader import validate_movies, DatasetError, REQUIRED_COLUMNS

def sample():
    return pd.DataFrame([["1","Film","Tamil","Drama",2020,8.0,"A plot."]], columns=REQUIRED_COLUMNS)

def test_valid_dataset_loads():
    assert len(validate_movies(sample())) == 1

def test_empty_dataset_rejected():
    with pytest.raises(DatasetError):
        validate_movies(pd.DataFrame(columns=REQUIRED_COLUMNS))

def test_missing_column_rejected():
    with pytest.raises(DatasetError):
        validate_movies(sample().drop(columns=["plot"]))

def test_duplicate_ids_rejected():
    df = pd.concat([sample(), sample()], ignore_index=True)
    df.loc[1, "title"] = "Another Film"
    with pytest.raises(DatasetError):
        validate_movies(df)

def test_invalid_rating_rejected():
    df = sample()
    df.loc[0, "rating"] = 11
    with pytest.raises(DatasetError):
        validate_movies(df)

def test_invalid_year_rejected():
    df = sample()
    df.loc[0, "year"] = 1700
    with pytest.raises(DatasetError):
        validate_movies(df)
