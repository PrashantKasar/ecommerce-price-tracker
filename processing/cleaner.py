import pandas as pd

def clean_data(products):
    df = pd.DataFrame(products)

    df["source"] = df["source"].str.strip().str.title()

    df["name"] = (
        df["name"]
        .str.lower()
        .str.replace(r"[^a-z0-9 ]", "", regex=True)
        .str.strip()
    )

    # Convert price
    df["price"] = (
        df["price"]
        .astype(str)
        .str.replace("£", "", regex=False)
        .str.replace("Â", "", regex=False)
        .astype(float)
    )

    # Rating mapping
    rating_map = {
        "One": 1, "Two": 2, "Three": 3,
        "Four": 4, "Five": 5
    }

    df["rating"] = df["rating"].map(rating_map)

    df.dropna(inplace=True)

    df["scraped_at"] = pd.Timestamp.now()

    return df



