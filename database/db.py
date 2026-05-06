from sqlalchemy import create_engine
from utils.config import DB_CONFIG

def get_engine():
    url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@" \
          f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    
    engine = create_engine(url)
    return engine

def store_data(df):
    engine = get_engine()
    df.to_sql("product_prices", con=engine, if_exists="append", index=False)