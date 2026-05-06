def compare_prices(df):
    # Group same product from different sites
    comparison = (
        df.groupby("name")
        .agg(
            min_price = ("price", "min"),
            max_price = ("price", "max"),
            sources = ("source", lambda x: list(x))
        )
        .reset_index()
    )

    return comparison