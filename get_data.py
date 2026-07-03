"""Download every dataset Movement 1 needs. Robust: tries fallbacks, reports status."""
import io
import os
import zipfile

import pandas as pd
import requests

DATA = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (build-sprint)"}


def grab(url, timeout=60):
    r = requests.get(url, headers=H, timeout=timeout)
    r.raise_for_status()
    return r


def save_csv(name, urls):
    """Try each url until one parses as a CSV; save to data/<name>."""
    for url in urls:
        try:
            r = grab(url)
            df = pd.read_csv(io.StringIO(r.text))
            path = os.path.join(DATA, name)
            df.to_csv(path, index=False)
            print(f"[ok]   {name:28s} {df.shape[0]:>6} rows x {df.shape[1]:<2} cols  <- {url[:60]}")
            return df
        except Exception as e:
            print(f"[skip] {name:28s} {type(e).__name__}: {str(e)[:50]}  <- {url[:50]}")
    print(f"[FAIL] {name:28s} all sources failed")
    return None


# 1. Titanic (Activities 01, 04)
save_csv("titanic.csv", [
    "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv",
])

# 2. Ames / House Prices (Activity 02, 06)
save_csv("house_prices.csv", [
    "https://raw.githubusercontent.com/rasbt/python-machine-learning-book-3rd-edition/master/ch10/AmesHousing.csv",
    "https://raw.githubusercontent.com/jbrownlee/Datasets/master/housing.csv",
])

# 3. Telco churn (Activity 03)
save_csv("telco_churn.csv", [
    "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv",
])

# 4. Mall customers (Activity 05)
save_csv("mall_customers.csv", [
    "https://raw.githubusercontent.com/SteffiPeTaffy/machineLearningAZ/master/Machine%20Learning%20A-Z%20Template%20Folder/Part%204%20-%20Clustering/Section%2024%20-%20K-Means%20Clustering/Mall_Customers.csv",
    "https://raw.githubusercontent.com/akmand/datasets/main/mall_customers.csv",
])

# 5. Airline passengers - strong trend + seasonality (Activity 08)
save_csv("airline_passengers.csv", [
    "https://raw.githubusercontent.com/jbrownlee/Datasets/master/airline-passengers.csv",
])

# 6. Our World in Data - life expectancy vs GDP (Activity 07, real decision)
save_csv("owid_life_expectancy.csv", [
    "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/Life%20expectancy%20(Riley%202005%2C%20Clio%20Infra%2C%20and%20UN%20(2019))/Life%20expectancy%20(Riley%202005%2C%20Clio%20Infra%2C%20and%20UN%20(2019)).csv",
])

# 7. MovieLens small (Activity 09) - zip with ratings.csv + movies.csv
try:
    r = grab("https://files.grouplens.org/datasets/movielens/ml-latest-small.zip", timeout=120)
    z = zipfile.ZipFile(io.BytesIO(r.content))
    for member in ("ml-latest-small/ratings.csv", "ml-latest-small/movies.csv"):
        out = os.path.join(DATA, os.path.basename(member))
        with z.open(member) as src, open(out, "wb") as dst:
            dst.write(src.read())
        rows = sum(1 for _ in open(out, encoding="utf-8")) - 1
        print(f"[ok]   {os.path.basename(member):28s} {rows:>6} rows  <- movielens zip")
except Exception as e:
    print(f"[FAIL] movielens  {type(e).__name__}: {e}")

print("\nFiles in data/:")
for f in sorted(os.listdir(DATA)):
    print("  ", f, f"({os.path.getsize(os.path.join(DATA, f)):,} bytes)")
