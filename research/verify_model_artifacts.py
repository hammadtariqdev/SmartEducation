import json
import math
from pathlib import Path

import joblib
import pandas as pd

from academics.prediction_services import predict_final_grade

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = (
    PROJECT_ROOT
    / "research"
    / "data"
    / "raw"
    / "uci-student-performance"
    / "student-mat.csv"
)
MODEL_DIR = PROJECT_ROOT / "research" / "models"


def main():
    data = pd.read_csv(DATA_PATH, sep=";")
    example = data.iloc[[0]]
    actual_grade = float(example.iloc[0]["G3"])
    actual_risk = int(actual_grade < 10)

    classification_metadata = json.loads(
        (MODEL_DIR / "metadata.json").read_text(encoding="utf-8")
    )
    for scenario in ("early", "later"):
        artifact = joblib.load(MODEL_DIR / f"{scenario}_random_forest.joblib")
        feature_columns = artifact["feature_columns"]
        prediction = int(artifact["pipeline"].predict(example[feature_columns])[0])
        if prediction not in (0, 1):
            raise RuntimeError(f"Invalid {scenario} classifier output.")
        print(
            f"{scenario.title()} classifier loaded; predicted risk={prediction}, "
            f"actual research label={actual_risk}; "
            f"threshold={classification_metadata['threshold']}"
        )

    regression_metadata = json.loads(
        (MODEL_DIR / "regression_metadata.json").read_text(encoding="utf-8")
    )
    for scenario in ("early", "later"):
        artifact = joblib.load(MODEL_DIR / f"{scenario}_regression_pipeline.joblib")
        prediction = float(
            artifact["pipeline"].predict(example[artifact["feature_columns"]])[0]
        )
        if not math.isfinite(prediction):
            raise RuntimeError(f"Invalid {scenario} regression output.")
        metrics = regression_metadata[scenario]["holdout_metrics"]
        print(
            f"{scenario.title()} regression loaded; actual-row smoke prediction="
            f"{prediction:.2f}; held-out MAE={metrics['mae']:.3f}, "
            f"RMSE={metrics['rmse']:.3f}, R2={metrics['r2']:.3f}"
        )

    category_artifact = joblib.load(
        MODEL_DIR / "grade_g1_g2_category_classifier.joblib"
    )
    expected_category = str(
        category_artifact["model"].predict(
            example[category_artifact["feature_columns"]].to_numpy()
        )[0]
    )
    if expected_category not in category_artifact["categories"]:
        raise RuntimeError("Invalid G1/G2 classification output.")

    prediction = predict_final_grade(
        example.iloc[0]["G1"],
        example.iloc[0]["G2"],
    )
    if not all(
        math.isfinite(prediction[name]) for name in ("random_forest", "deep_learning")
    ):
        raise RuntimeError("Invalid G1/G2 research-demo model output.")
    if prediction["performance_category"] != expected_category:
        raise RuntimeError("Django category inference differs from artifact output.")
    print(
        "G1/G2 Django research service loaded both models; "
        f"actual-row RF={prediction['random_forest']:.1f}, "
        f"PyTorch={prediction['deep_learning']:.1f}, "
        f"category={prediction['performance_category']}; "
        f"actual G3={actual_grade:.1f} (smoke test only, not a held-out evaluation)."
    )


if __name__ == "__main__":
    main()
