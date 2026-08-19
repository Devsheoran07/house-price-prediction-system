# 🏡 House Price Prediction System

An end-to-end Machine Learning web application built with **Flask**, **Scikit-Learn**, and **JavaScript** to predict house prices across various Indian states, formatted in Lakhs and Crores (INR).

---

## 📌 Features

- **Interactive UI:** Clean, responsive web interface built with HTML5, CSS3, and JavaScript.
- **Dynamic Predictions:** Real-time house price estimation using a trained Machine Learning regression model (`.joblib`).
- **Currency Formatting:** Automatically formats predicted output into **Lakh** and **Crore (₹ INR)**.
- **Auto-Model Generation:** Checks for the presence of the trained model file on startup and generates it via `train_model.py` if missing.

---

## 📁 Project Structure

```text
House-Price-Prediction-System/
│
├── static/
│   ├── script.js             # Client-side validation & AJAX request handling
│   └── style.css             # Frontend styling
│
├── templates/
│   └── index.html            # Main web page layout & form
│
├── app.py                    # Flask application & API routes
├── train_model.py            # Model training & serialization script
├── house_price_model.joblib  # Saved trained ML model
├── .gitignore                # Files/folders ignored by Git
└── README.md                 # Project documentation
