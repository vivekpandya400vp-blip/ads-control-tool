import pandas as pd
from config import get_brand

def load_data():
    df = pd.read_csv("campaigns.csv")
    df["brand"] = df["campaign_name"].apply(get_brand)
    return df

def filter_by_brand(df, user):
    if user["role"] == "admin":
        return df
    return df[df["brand"] == user["brand"]]
