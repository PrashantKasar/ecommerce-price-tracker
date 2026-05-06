import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

# =========================
# DB CONNECTION
# =========================

engine = create_engine(
    f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@localhost/{os.getenv('DB_NAME')}"
)

# =========================
# LOAD DATA
# =========================

df = pd.read_sql("SELECT * FROM product_prices", engine)

# =========================
# ✅ CLEAN DATA (IMPORTANT)
# =========================

# Keep only required sources
df["source"] = df["source"].str.strip().str.lower()
df = df[df["source"].isin(["amazon", "booktoscrape"])]

# Remove unnecessary columns (adjust if needed)
keep_cols = ["name", "price", "rating", "source"]
df = df[keep_cols]

# =========================
# TITLE
# =========================

st.title("E-commerce Price Tracker")

st.write("Available Sources:", df["source"].unique())

# =========================
# SIDEBAR FILTERS
# =========================

st.sidebar.header("Search")
search = st.sidebar.text_input("Product Name")

if search:
    df = df[df["name"].str.contains(search, case=False)]

# Price filter
st.sidebar.header("Price Filter")
max_price = int(df["price"].max()) if not df.empty else 1000
price_limit = st.sidebar.slider("Max Price", 0, max_price, max_price)

df = df[df["price"] <= price_limit]

# Rating filter
st.sidebar.header("Rating")
rating = st.sidebar.selectbox("Select Rating", ["All", 1, 2, 3, 4, 5])

if rating != "All":
    df = df[df["rating"] == rating]

# =========================
# METRICS
# =========================

st.subheader("Key Metrics")

col1, col2, col3 = st.columns(3)

col1.metric("Total Products", len(df))
col2.metric("Avg Price", round(df["price"].mean(), 2) if not df.empty else 0)
col3.metric("Min Price", df["price"].min() if not df.empty else 0)

# =========================
# DATA TABLE
# =========================

st.subheader("Product Data")
st.dataframe(df, width="stretch")

# =========================
# PRICE COMPARISON
# =========================

st.subheader("Price Comparison")

comparison_df = df.pivot_table(
    index="name",
    columns="source",
    values="price",
    aggfunc="min"
).reset_index()

# Rename columns
comparison_df.rename(columns={
    "Amazon": "amazon",
    "BooksToScrape": "books"
}, inplace=True)

# Ensure columns exist
for col in ["amazon", "books"]:
    if col not in comparison_df.columns:
        comparison_df[col] = None

# Convert to numeric
comparison_df[["amazon", "books"]] = comparison_df[
    ["amazon", "books"]
].apply(pd.to_numeric, errors="coerce")

# =========================
# BEST PRICE
# =========================

comparison_df["best_price"] = comparison_df[
    ["amazon", "books"]
].min(axis=1)

def get_best_site(row):
    prices = {
        "Amazon": row["amazon"],
        "Books": row["books"]
    }
    prices = {k: v for k, v in prices.items() if pd.notna(v)}
    return min(prices, key=prices.get) if prices else "N/A"

comparison_df["best_site"] = comparison_df.apply(get_best_site, axis=1)

# =========================
# DISPLAY CLEAN TABLE
# =========================

# st.dataframe(
#     comparison_df[[
#         "name", "amazon", "books", "best_price", "best_site"
#     ]].fillna("N/A"),
#     use_container_width=True
# )

display_df = comparison_df.copy()

for col in ["amazon", "books", "best_price"]:
    display_df[col] = display_df[col].apply(
        lambda x: "N/A" if pd.isna(x) else round(x, 2)
    )

# st.dataframe(display_df, width="stretch")

# Show table
st.dataframe(
    display_df[["name", "amazon", "books", "best_price", "best_site"]],
    width="stretch"
)

# =========================
# INSIGHTS
# =========================

st.subheader("Insights")

col1, col2 = st.columns(2)

col1.metric("Unique Products", comparison_df["name"].nunique())
col2.metric("Cheapest Price", comparison_df["best_price"].min())

# Remove duplicates based on product name + source
df_unique = df.drop_duplicates(subset=["name", "source"])

# =========================
# TOP 5 CHEAPEST
# =========================

# Get cheapest price per product
df_unique = df.groupby("name", as_index=False).agg({
    "price": "min",
    "rating": "max",
    "source": "first"
})

# Top 5 cheapest unique products
top5 = df_unique.nsmallest(5, "price")

st.dataframe(top5, width="stretch")

# =========================
# CHARTS
# =========================

st.subheader("Price Distribution")
st.line_chart(df["price"])

st.subheader("Price Histogram")
st.bar_chart(df["price"])

# =========================
# DOWNLOAD
# =========================

st.subheader("Download Data")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV",
    data=csv,
    file_name="clean_products.csv",
    mime="text/csv"
)
