import pickle
from pathlib import Path

import joblib
import torch

from academics.prediction_models import GradePredictionNetwork

MODEL_DIR = Path(__file__).resolve().parent.parent / "research" / "models"
RANDOM_FOREST_PATH = MODEL_DIR / "grade_g1_g2_random_forest.joblib"
DEEP_LEARNING_PATH = MODEL_DIR / "grade_g1_g2_dl_state.pt"
DEEP_LEARNING_SCALER_PATH = MODEL_DIR / "grade_g1_g2_dl_scaler.joblib"
CATEGORY_MODEL_PATH = MODEL_DIR / "grade_g1_g2_category_classifier.joblib"


class PredictionServiceError(Exception):
    """Raised when the research prediction models cannot be used."""


def _validate_grade(value):
    try:
        grade = float(value)
    except (TypeError, ValueError):
        raise PredictionServiceError(
            "Enter whole-number grades between 0 and 20."
        ) from None

    if not 0 <= grade <= 20 or not grade.is_integer():
        raise PredictionServiceError("Enter whole-number grades between 0 and 20.")

    return grade


def predict_final_grade(g1, g2):
    first_grade = _validate_grade(g1)
    second_grade = _validate_grade(g2)

    try:
        random_forest = joblib.load(RANDOM_FOREST_PATH)
        random_forest_prediction = float(
            random_forest.predict([[first_grade, second_grade]])[0]
        )
        category_artifact = joblib.load(CATEGORY_MODEL_PATH)
        category_prediction = str(
            category_artifact["model"].predict([[first_grade, second_grade]])[0]
        )
        if category_prediction not in category_artifact["categories"]:
            raise ValueError("The category model returned an unknown label.")

        scaler = joblib.load(DEEP_LEARNING_SCALER_PATH)
        model = GradePredictionNetwork()
        model.load_state_dict(
            torch.load(
                DEEP_LEARNING_PATH,
                map_location="cpu",
                weights_only=True,
            )
        )
        model.eval()

        scaled_grades = scaler.transform([[first_grade, second_grade]])
        with torch.inference_mode():
            deep_learning_prediction = float(
                model(torch.tensor(scaled_grades, dtype=torch.float32)).item()
            )
    except FileNotFoundError as error:
        raise PredictionServiceError(
            "The research prediction models are not available. "
            "Ask the administrator to prepare the research model artifacts."
        ) from error
    except (
        AttributeError,
        EOFError,
        ImportError,
        IndexError,
        KeyError,
        OSError,
        pickle.UnpicklingError,
        RuntimeError,
        TypeError,
        ValueError,
    ) as error:
        raise PredictionServiceError(
            "The research prediction models could not be loaded."
        ) from error

    return {
        "random_forest": round(min(max(random_forest_prediction, 0), 20), 1),
        "deep_learning": round(min(max(deep_learning_prediction, 0), 20), 1),
        "performance_category": category_prediction,
    }
