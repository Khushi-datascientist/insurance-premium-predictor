import pickle
import pandas as pd

# Load the trained scikit-learn pipeline (binary file -> read in 'rb' mode)
with open('model/model.pkl', 'rb') as f:
    model = pickle.load(f)

# Model version (set manually; MLflow's Model Registry can track this automatically)
Model_Version = '1.0.0'

# Class labels known to the model (e.g. High / Low / Medium).
# RandomForest can return probabilities for each class -> used as confidence.
class_labels = model.classes_.tolist()


def predict_output(user_input: dict):
    # Wrap the dict in a list -> a one-row DataFrame, which is what the pipeline was trained on
    input_df = pd.DataFrame([user_input])

    predicted_class = model.predict(input_df)[0]

    # Probability of each class, e.g. [High, Low, Medium]
    probabilities = model.predict_proba(input_df)[0]
    confidence = max(probabilities)

    # Convert numpy floats to plain floats so the result is JSON-serialisable
    class_probs = dict(zip(class_labels, (round(float(p), 4) for p in probabilities)))

    return {
        "predicted_category": str(predicted_class),
        "confidence": round(float(confidence), 4),
        "class_probabilities": class_probs,
    }
