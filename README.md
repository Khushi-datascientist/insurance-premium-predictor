# 🏥 Insurance Premium Category Predictor

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange?style=flat-square&logo=scikitlearn&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat-square&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red?style=flat-square&logo=streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

An end-to-end machine-learning project that predicts a person's **insurance premium category (Low / Medium / High)** from basic personal details, using a scikit-learn Random Forest pipeline. The model is served through a **FastAPI** backend, consumed by an interactive **Streamlit** frontend, and can be containerised with **Docker**.

> **Scope note:** this is an educational / portfolio project. It predicts the premium category *as labelled in the training dataset*; it is not an actuarial model and must not be used for real insurance pricing or underwriting decisions — see [Known Limitations](#️-known-limitations-read-this) below.

---

## 📌 Overview

Insurers decide premiums using a person's health, lifestyle and demographic risk factors. This project turns raw inputs (age, weight, height, income, smoking status, city, occupation) into engineered risk features and uses them to classify the expected premium category, exposing the result through a validated REST API and a simple web UI.

## 🎯 Problem Statement

Given a person's details, predict which insurance premium category they fall into:

- **Low** — lower-risk profile
- **Medium** — moderate-risk profile
- **High** — higher-risk profile

## ✨ Features

- 🧮 **Feature engineering** from raw inputs: BMI, age group, lifestyle risk and city tier
- 🤖 **Random Forest pipeline** (one-hot encoding + classifier) saved as a single `model.pkl`
- ✅ **Input validation** with Pydantic (age, height and weight ranges, allowed occupations, automatic city-name cleaning)
- 🚀 **FastAPI backend** with `/`, `/health` and `/predict` endpoints and auto-generated Swagger docs
- 📊 **Rich predictions**: predicted category, confidence score and per-class probabilities
- 🖥️ **Streamlit frontend** for non-technical users
- 🐳 **Dockerfile** for one-command API deployment
- 📓 **Full training notebook** covering exploration, feature engineering and model fitting

## 🛠️ Tech Stack

| Category | Tools |
| --- | --- |
| Language | Python 3.11 |
| Data | Pandas, NumPy |
| ML | scikit-learn (Pipeline, ColumnTransformer, OneHotEncoder, RandomForestClassifier) |
| API | FastAPI, Uvicorn, Pydantic v2 |
| Frontend | Streamlit |
| Deployment | Docker |
| Dev environment | Jupyter Notebook |

## 📂 Dataset

`data/insurance_350_records.csv` — 350 records.

| Column | Description |
| --- | --- |
| `age` | Age in years |
| `weight` | Weight in kg |
| `height` | Height in metres |
| `income_lpa` | Annual income in lakhs per annum (LPA) |
| `smoker` | Whether the person smokes (`True` / `False`) |
| `city` | City of residence |
| `occupation` | One of 10 occupations (e.g. `doctor`, `teacher`, `student`) |
| `insurance_premium_category` | **Target** — `Low`, `Medium` or `High` |

| Metric | Value |
| --- | --- |
| Rows | 350 |
| Missing values | 0 |
| Duplicate rows | 0 |
| Class balance | Low 245 (70.0%) · Medium 82 (23.4%) · High 23 (6.6%) — **imbalanced** |

## 📁 Project Structure

```
insurance-premium-predictor/
│
├── app.py                          # FastAPI application (/, /health, /predict)
├── frontend.py                     # Streamlit UI that calls the API
├── Dockerfile                      # Container image for the API
├── requirements.txt                # Pinned Python dependencies
├── README.md
├── LICENSE
├── .gitignore
├── .dockerignore
│
├── config/
│   └── city_tier.py                # Tier 1 / Tier 2 city lists
│
├── data/
│   └── insurance_350_records.csv   # Training dataset
│
├── model/
│   ├── model.pkl                   # Trained scikit-learn pipeline
│   └── predict.py                  # Model loading + prediction logic
│
├── schema/
│   ├── user_input.py               # Request validation + computed features
│   └── prediction_response.py      # Response schema
│
└── notebooks/
    └── ml.ipynb                    # EDA, feature engineering, model training
```

## 🧪 Step 1 — Feature Engineering

The API computes the same four features the model was trained on, directly from the raw request (`schema/user_input.py`):

| Feature | Rule |
| --- | --- |
| `bmi` | `weight / height²` |
| `age_group` | `< 25` → young · `< 45` → adult · `< 60` → middle_age · otherwise senior |
| `lifestyle_risk` | smoker **and** BMI > 30 → high · smoker **and** BMI > 27 → medium · otherwise low |
| `city_tier` | Tier 1 metros → `1` · Tier 2 cities → `2` · anything else → `3` |

The final model uses six inputs: `bmi`, `income_lpa`, `age_group`, `lifestyle_risk`, `city_tier` and `occupation`.

## 🤖 Step 2 — Model

A single scikit-learn `Pipeline`:

1. **ColumnTransformer** — one-hot encodes the categorical features (`age_group`, `lifestyle_risk`, `occupation`, `city_tier`) and passes the numeric ones (`bmi`, `income_lpa`) through unchanged.
2. **RandomForestClassifier** (`random_state=42`).

Keeping preprocessing and the classifier in one pipeline means the saved `model.pkl` accepts the engineered DataFrame directly, with no separate encoder file to keep in sync.

| Setting | Value |
| --- | --- |
| Train / test split | 80% / 20% (`random_state=1`) |
| Test accuracy | **74.3%** (70 held-out records) |

## 🔌 Step 3 — REST API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Welcome message |
| GET | `/health` | Health check, model version and model-loaded status |
| POST | `/predict` | Predict the premium category |

Interactive docs are available at `/docs` once the server is running.

**Example request**

```json
{
  "age": 35,
  "weight": 70.5,
  "height": 1.72,
  "income_lpa": 12.0,
  "smoker": false,
  "city": "Mumbai",
  "occupation": "software_engineer"
}
```

**Example response**

```json
{
  "predicted_category": "Low",
  "confidence": 0.97,
  "class_probabilities": { "High": 0.0, "Low": 0.97, "Medium": 0.03 }
}
```

Valid `occupation` values: `government_job`, `teacher`, `retired`, `business_owner`, `software_engineer`, `self_employed`, `doctor`, `private_job`, `unemployed`, `student`.

Invalid input (for example an unknown occupation or an age of 0) is rejected with a `422` validation error before it reaches the model.

## 🖥️ Step 4 — Streamlit App

- Number inputs for age, weight, height and income, a smoker selector, a city box and an occupation dropdown
- One click to call the API and display the predicted premium category
- Friendly error message if the API server is not running
- API address configurable through the `API_URL` environment variable (default `http://127.0.0.1:8000/predict`)

## 🚀 Installation

```bash
git clone https://github.com/Khushi-datascientist/insurance-premium-predictor.git
cd insurance-premium-predictor

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## ▶️ How to Run

The trained model (`model/model.pkl`) is already included.

**1. Start the API**

```bash
uvicorn app:app --reload
```

API: http://127.0.0.1:8000 · Docs: http://127.0.0.1:8000/docs

**2. Start the frontend** (in a second terminal)

```bash
streamlit run frontend.py
```

**Or run the API with Docker**

```bash
docker build -t insurance-api .
docker run -p 8000:8000 insurance-api
```

To retrain the model, run `notebooks/ml.ipynb` and move the generated `model.pkl` into the `model/` folder.

> `model.pkl` was trained with **scikit-learn 1.8.0**, so `requirements.txt` pins that exact version. Loading it with a different version can break or give wrong results.

## ⚠️ Known Limitations (read this)

1. **Small dataset.** The model is trained on only 350 records and evaluated on 70, so reported accuracy is a rough estimate with high variance.
2. **Class imbalance.** 70% of records are `Low`. Always predicting `Low` would already score about 70%, so the 74.3% test accuracy is only modestly above that baseline. Per-class precision and recall (especially for the rare `High` class, 23 records) have not been evaluated yet.
3. **Not a real pricing model.** The categories come from the dataset's labels. This project must not be used for actual underwriting or premium decisions.
4. **Hand-written city tiers.** Tiers come from short lists in `config/city_tier.py`. Cities not listed (for example Bangalore, Lucknow and Ahmedabad, which do appear in the dataset) default to tier 3.
5. **Training / serving city mismatch.** The model was trained with misspelled city names in the notebook's tier lists, so Hyderabad and Kolkata were treated as tier 3 during training. The API uses the corrected spellings (tier 1). Retraining with the corrected lists will remove this mismatch.
6. **Mild-to-no tuning.** The Random Forest uses default hyperparameters; no cross-validation or hyperparameter search has been done.

## 🔮 Future Improvements

- Retrain with the corrected city-tier lists under the pinned scikit-learn version
- Report per-class precision, recall, F1 and a confusion matrix; handle imbalance with `class_weight` or resampling
- Cross-validation and hyperparameter search (`GridSearchCV`) and a comparison with Logistic Regression, Gradient Boosting and XGBoost
- Add feature-importance plots to the notebook and the app
- Collect more data and expand the city-tier lists
- Add unit tests and a CI workflow (GitHub Actions)
- Deploy the API and the Streamlit app to the cloud

##  Author

**Khushi R**

AI & Data Science Graduate

- GitHub: [Khushi-datascientist](https://github.com/Khushi-datascientist)
- LinkedIn: [itz-khushi](https://www.linkedin.com/in/itz-khushi)

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
