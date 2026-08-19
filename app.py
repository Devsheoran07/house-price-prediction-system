import os
from flask import Flask, jsonify, render_template, request
import joblib
import pandas as pd
from train_model import STATE_BASE_RATES, build_and_save_model

app = Flask(__name__)

# Ensure model exists
MODEL_FILE = "house_price_model.joblib"
if not os.path.exists(MODEL_FILE):
  build_and_save_model()

model = joblib.load(MODEL_FILE)


def format_inr(val):
  if val >= 10000000:
    return f"₹ {val / 10000000:.2f} Crore"
  elif val >= 100000:
    return f"₹ {val / 100000:.2f} Lakh"
  else:
    return f"₹ {val:,.0f}"


@app.route("/")
def home():
  states = sorted(list(STATE_BASE_RATES.keys()))
  return render_template("index.html", states=states)


@app.route("/predict", methods=["POST"])
def predict():
  try:
    data = request.get_json()

    state = data.get("state")
    bhk = int(data.get("bhk"))
    bathrooms = int(data.get("bathrooms"))
    area_sqft = float(data.get("area_sqft"))
    age = int(data.get("age"))
    zone = data.get("zone")

    input_df = pd.DataFrame([{
        "state": state,
        "bhk": bhk,
        "bathrooms": bathrooms,
        "area_sqft": area_sqft,
        "age": age,
        "zone": zone,
    }])

    predicted_price = float(model.predict(input_df)[0])
    rate_per_sqft = predicted_price / area_sqft

    return jsonify({
        "success": True,
        "formatted_price": format_inr(predicted_price),
        "range_lower": format_inr(predicted_price * 0.95),
        "range_upper": format_inr(predicted_price * 1.05),
        "rate_per_sqft": f"₹ {rate_per_sqft:,.0f} / sq.ft",
        "bhk": bhk,
        "bathrooms": bathrooms,
        "area_sqft": f"{area_sqft:,.0f} sq.ft",
        "zone": zone,
        "state": state,
    })
  except Exception as e:
    return jsonify({"success": False, "error": str(e)}), 400


if __name__ == "__main__":
  app.run(debug=True, port=5000)