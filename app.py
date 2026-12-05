from fastapi import FastAPI
from fastapi.responses import JSONResponse
import pandas as pd

from schema.user_input import UserInput
from schema.prediction_response import PredictionResponse
from model.predict import predict_output, model, Model_Version

# Create the FastAPI app
app = FastAPI(title="Insurance Premium Category API")


# Human-readable home endpoint
@app.get('/')
def home():
    return {'message': 'Insurance premium prediction API'}


# Machine-readable health check (e.g. for AWS load balancers)
@app.get('/health')
def health_check():
    return {
        "status": "OK",
        "version": Model_Version,
        "model_loaded": model is not None,
    }


# The incoming JSON is validated by the UserInput pydantic model, and the
# outgoing result is validated by PredictionResponse.
@app.post('/predict', response_model=PredictionResponse)
def predict_premium(data: UserInput):

    # Features the model was trained on (several are computed fields in UserInput)
    user_input = {
        'bmi': data.bmi,
        'age_group': data.age_group,
        'lifestyle_risk': data.lifestyle_risk,
        'city_tier': data.city_tier,
        'income_lpa': data.income_lpa,
        'occupation': data.occupation,
    }

    try:
        return predict_output(user_input)
    except Exception as e:
        return JSONResponse(status_code=500, content={"detail": str(e)})
