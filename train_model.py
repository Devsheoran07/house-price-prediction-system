import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

STATE_BASE_RATES = {
    # 28 States
    "Andhra Pradesh": 5800,
    "Arunachal Pradesh": 3800,
    "Assam": 4800,
    "Bihar": 5200,
    "Chhattisgarh": 4200,
    "Goa": 11500,
    "Gujarat": 6500,
    "Haryana": 11000,
    "Himachal Pradesh": 6800,
    "Jharkhand": 4600,
    "Karnataka": 9500,
    "Kerala": 6800,
    "Madhya Pradesh": 5100,
    "Maharashtra": 18500,
    "Manipur": 3800,
    "Meghalaya": 4600,
    "Mizoram": 3900,
    "Nagaland": 3800,
    "Odisha": 5400,
    "Punjab": 5800,
    "Rajasthan": 5200,
    "Sikkim": 5100,
    "Tamil Nadu": 7800,
    "Telangana": 8200,
    "Tripura": 3800,
    "Uttar Pradesh": 7200,
    "Uttarakhand": 6400,
    "West Bengal": 6200,
    # 8 Union Territories
    "Andaman and Nicobar Islands": 6200,
    "Chandigarh": 14000,
    "Dadra and Nagar Haveli and Daman and Diu": 4800,
    "Delhi (NCT)": 16500,
    "Jammu and Kashmir": 5400,
    "Ladakh": 4800,
    "Lakshadweep": 4200,
    "Puducherry": 6900,
}


def build_and_save_model():
  np.random.seed(42)
  records = []

  for state, base_rate in STATE_BASE_RATES.items():
    for _ in range(120):
      bhk = int(
          np.random.choice([1, 2, 3, 4, 5], p=[0.15, 0.40, 0.30, 0.12, 0.03])
      )
      mean_area = {1: 550, 2: 1050, 3: 1600, 4: 2500, 5: 3800}[bhk]
      area_sqft = int(
          np.clip(np.random.normal(mean_area, mean_area * 0.12), 250, 8000)
      )

      bathrooms = int(
          min(
              max(1, bhk + np.random.choice([-1, 0, 1], p=[0.15, 0.75, 0.10])),
              6,
          )
      )
      age = int(np.random.randint(0, 31))
      zone = str(np.random.choice(["Urban", "Suburban"], p=[0.65, 0.35]))

      zone_mult = 1.0 if zone == "Urban" else 0.72
      age_factor = max(0.65, 1.0 - (age * 0.012))

      price = (
          area_sqft
          * base_rate
          * zone_mult
          * age_factor
          * np.random.uniform(0.96, 1.04)
      )

      records.append({
          "state": state,
          "bhk": bhk,
          "bathrooms": bathrooms,
          "area_sqft": area_sqft,
          "age": age,
          "zone": zone,
          "price": round(price),
      })

  df = pd.DataFrame(records)

  categorical_cols = ["state", "zone"]
  numeric_cols = ["bhk", "bathrooms", "area_sqft", "age"]

  preprocessor = ColumnTransformer(
      transformers=[
          ("num", "passthrough", numeric_cols),
          ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_cols),
      ]
  )

  pipeline = Pipeline(
      steps=[
          ("preprocessor", preprocessor),
          (
              "regressor",
              RandomForestRegressor(
                  n_estimators=120, max_depth=16, random_state=42, n_jobs=-1
              ),
          ),
      ]
  )

  X = df.drop(columns=["price"])
  y = df["price"]

  pipeline.fit(X, y)
  joblib.dump(pipeline, "house_price_model.joblib")
  print(
      "Pipeline trained successfully and saved to 'house_price_model.joblib'."
  )


if __name__ == "__main__":
  build_and_save_model()