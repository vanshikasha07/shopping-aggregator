import requests
import pandas as pd

WOMENS_BAGS_URL = "https://dummyjson.com/products/category/womens-bags"
MENS_BAGS_URL = "https://dummyjson.com/products/category/mens-bags"

w = requests.get(WOMENS_BAGS_URL).json()["products"]
m = requests.get(MENS_BAGS_URL).json()["products"]

all_items = w + m

df = pd.DataFrame(all_items)

print("Total bag items:", len(df))
print(df[["id", "title", "category"]])
