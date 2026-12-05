# Insurance Premium Category Predictor

A machine-learning project that predicts a person's **insurance premium category** (Low / Medium / High) from basic personal details. The trained model is served through a **FastAPI** backend and used by a **Streamlit** frontend. The API can be containerised with **Docker**.

## How it works

1. **Input:** age, weight, height, annual income (LPA), smoker status, city and occupation.
2. **Feature engineering** (done in `schema/user_input.py` with Pydantic computed fields):
   - `bmi` from weight and height
   - `age_group` (young / adult / middle_age / senior)
   - `lifestyle_risk` (low / medium / high, from smoker status and BMI)
   - `city_tier` (1, 2 or 3, from `config/city_tier.py`)
3. **Model:** a scikit-learn pipeline (preprocessing + Random Forest classifier), trained in `notebooks/ml.ipynb` and saved as `model/model.pkl`.
4. **Output:** predicted category, confidence score and per-class probabilities.

## Project structure

```
.
├── app.py                     # FastAPI application (/, /health, /predict)
├── frontend.py                # Streamlit UI that calls the API
├── Dockerfile                 # Container image for the API
├── requirements.txt           # Python dependencies
├── config/
│   └── city_tier.py           # Tier 1 / Tier 2 city lists
├── model/
│   ├── model.pkl              # Trained scikit-learn pipeline
│   └── predict.py             # Model loading + prediction logic
├── schema/
│   ├── user_input.py          # Request validation + computed features
│   └── prediction_response.py # Response schema
├── data/
│   └── insurance_350_records.csv   # Training dataset (350 records)
└── notebooks/
    └── ml.ipynb               # EDA, feature engineering, model training
```

## Getting started

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the API

```bash
uvicorn app:app --reload
```

- API: http://127.0.0.1:8000
- Interactive docs: http://127.0.0.1:8000/docs

### 3. Run the frontend

In a second terminal:

```bash
streamlit run frontend.py
```

### 4. Or run the API with Docker

```bash
docker build -t insurance-api .
docker run -p 8000:8000 insurance-api
```

## API

| Method | Endpoint   | Description                    |
| ------ | ---------- | ------------------------------ |
| GET    | `/`        | Welcome message                |
| GET    | `/health`  | Health check + model status    |
| POST   | `/predict` | Predict the premium category   |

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

## Notes

- `model/model.pkl` was trained with **scikit-learn 1.8.0**, so `requirements.txt` pins that exact version. Unpickling with a different version can break or give wrong results.
- When running the frontend against an API on another host, set the `API_URL` environment variable (default: `http://127.0.0.1:8000/predict`).

## Tech stack

Python · pandas · scikit-learn · FastAPI · Pydantic · Streamlit · Docker

## Dataset

`data/insurance_350_records.csv`: 350 records with columns `age, weight, height, income_lpa, smoker, city, occupation, insurance_premium_category`.
