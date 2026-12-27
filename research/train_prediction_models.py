import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    make_scorer,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
)
from sklearn.model_selection import (
    KFold,
    StratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.preprocessing import StandardScaler
from torch import nn

from academics.prediction_models import GradePredictionNetwork

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = (
    PROJECT_ROOT
    / "research"
    / "data"
    / "raw"
    / "uci-student-performance"
    / "student-mat.csv"
)
MODEL_DIR = PROJECT_ROOT / "research" / "models"
FEATURE_COLUMNS = ["G1", "G2"]
TARGET_COLUMN = "G3"
RANDOM_STATE = 42
EPOCHS = 200
CATEGORY_LABELS = (
    "Lower (0-9)",
    "Middle (10-14)",
    "Higher (15-20)",
)


def _train_network(features, targets):
    torch.manual_seed(RANDOM_STATE)
    model = GradePredictionNetwork()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    loss_function = nn.MSELoss()
    inputs = torch.tensor(features, dtype=torch.float32)
    labels = torch.tensor(targets, dtype=torch.float32).reshape(-1, 1)

    model.train()
    for _ in range(EPOCHS):
        optimizer.zero_grad()
        loss = loss_function(model(inputs), labels)
        loss.backward()
        optimizer.step()

    return model


def _metrics(actual, predicted):
    return {
        "mae": round(float(mean_absolute_error(actual, predicted)), 3),
        "rmse": round(float(np.sqrt(mean_squared_error(actual, predicted))), 3),
        "r2": round(float(r2_score(actual, predicted)), 3),
    }


def _cross_validate_regressor(estimator, features, targets, cv):
    scores = cross_validate(
        estimator,
        features,
        targets,
        cv=cv,
        scoring={
            "mae": "neg_mean_absolute_error",
            "rmse": "neg_root_mean_squared_error",
            "r2": "r2",
        },
        n_jobs=1,
    )
    return {
        "mae": round(float(-scores["test_mae"].mean()), 3),
        "rmse": round(float(-scores["test_rmse"].mean()), 3),
        "r2": round(float(scores["test_r2"].mean()), 3),
    }


def _cross_validate_network(features, targets, cv):
    fold_metrics = []
    for training_indices, validation_indices in cv.split(features):
        fold_features = features[training_indices]
        validation_features = features[validation_indices]
        scaler = StandardScaler()
        scaled_training = scaler.fit_transform(fold_features)
        scaled_validation = scaler.transform(validation_features)
        model = _train_network(scaled_training, targets[training_indices])
        model.eval()
        with torch.inference_mode():
            predictions = (
                model(torch.tensor(scaled_validation, dtype=torch.float32))
                .numpy()
                .reshape(-1)
            )
        fold_metrics.append(_metrics(targets[validation_indices], predictions))

    return {
        metric: round(float(np.mean([fold[metric] for fold in fold_metrics])), 3)
        for metric in ("mae", "rmse", "r2")
    }


def _performance_category(grade):
    if grade < 10:
        return CATEGORY_LABELS[0]
    if grade < 15:
        return CATEGORY_LABELS[1]
    return CATEGORY_LABELS[2]


def _classification_metrics(actual, predicted):
    return {
        "accuracy": round(float(accuracy_score(actual, predicted)), 3),
        "macro_precision": round(
            float(precision_score(actual, predicted, average="macro", zero_division=0)),
            3,
        ),
        "macro_recall": round(
            float(recall_score(actual, predicted, average="macro", zero_division=0)),
            3,
        ),
        "macro_f1": round(
            float(f1_score(actual, predicted, average="macro", zero_division=0)),
            3,
        ),
    }


def _cross_validate_classifier(estimator, features, targets, cv):
    scores = cross_validate(
        estimator,
        features,
        targets,
        cv=cv,
        scoring={
            "accuracy": "accuracy",
            "macro_precision": make_scorer(
                precision_score,
                average="macro",
                zero_division=0,
            ),
            "macro_recall": make_scorer(
                recall_score,
                average="macro",
                zero_division=0,
            ),
            "macro_f1": make_scorer(
                f1_score,
                average="macro",
                zero_division=0,
            ),
        },
        n_jobs=1,
    )
    return {
        metric: round(float(scores[f"test_{metric}"].mean()), 3)
        for metric in ("accuracy", "macro_precision", "macro_recall", "macro_f1")
    }


def main():
    data = pd.read_csv(DATASET_PATH, sep=";")
    features = data[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
    targets = data[TARGET_COLUMN].to_numpy(dtype=np.float32)

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        targets,
        test_size=0.2,
        random_state=RANDOM_STATE,
    )
    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    dummy_regressor = DummyRegressor(strategy="mean")
    dummy_cv_metrics = _cross_validate_regressor(
        dummy_regressor,
        x_train,
        y_train,
        cv,
    )
    dummy_regressor.fit(x_train, y_train)
    dummy_holdout_metrics = _metrics(
        y_test,
        dummy_regressor.predict(x_test),
    )

    evaluation_forest = RandomForestRegressor(
        n_estimators=200,
        random_state=RANDOM_STATE,
    )
    forest_cv_metrics = _cross_validate_regressor(
        evaluation_forest,
        x_train,
        y_train,
        cv,
    )
    evaluation_forest.fit(x_train, y_train)
    forest_metrics = _metrics(y_test, evaluation_forest.predict(x_test))

    evaluation_scaler = StandardScaler()
    scaled_train = evaluation_scaler.fit_transform(x_train)
    scaled_test = evaluation_scaler.transform(x_test)
    network_cv_metrics = _cross_validate_network(x_train, y_train, cv)
    evaluation_network = _train_network(scaled_train, y_train)
    evaluation_network.eval()
    with torch.inference_mode():
        network_predictions = (
            evaluation_network(torch.tensor(scaled_test, dtype=torch.float32))
            .numpy()
            .reshape(-1)
        )
    network_metrics = _metrics(y_test, network_predictions)

    categories = np.array([_performance_category(grade) for grade in targets])
    category_x_train, category_x_test, category_y_train, category_y_test = (
        train_test_split(
            features,
            categories,
            test_size=0.2,
            random_state=RANDOM_STATE,
            stratify=categories,
        )
    )
    category_cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_STATE,
    )
    category_dummy = DummyClassifier(strategy="most_frequent")
    category_dummy_cv = _cross_validate_classifier(
        category_dummy,
        category_x_train,
        category_y_train,
        category_cv,
    )
    category_dummy.fit(category_x_train, category_y_train)
    category_dummy_holdout = _classification_metrics(
        category_y_test,
        category_dummy.predict(category_x_test),
    )

    category_forest = RandomForestClassifier(
        n_estimators=200,
        random_state=RANDOM_STATE,
    )
    category_forest_cv = _cross_validate_classifier(
        category_forest,
        category_x_train,
        category_y_train,
        category_cv,
    )
    category_forest.fit(category_x_train, category_y_train)
    category_forest_holdout = _classification_metrics(
        category_y_test,
        category_forest.predict(category_x_test),
    )

    final_forest = RandomForestRegressor(
        n_estimators=200,
        random_state=RANDOM_STATE,
    )
    final_forest.fit(features, targets)

    final_category_forest = RandomForestClassifier(
        n_estimators=200,
        random_state=RANDOM_STATE,
    )
    final_category_forest.fit(features, categories)

    final_scaler = StandardScaler()
    scaled_features = final_scaler.fit_transform(features)
    final_network = _train_network(scaled_features, targets)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        final_forest,
        MODEL_DIR / "grade_g1_g2_random_forest.joblib",
    )
    joblib.dump(
        {
            "model": final_category_forest,
            "feature_columns": FEATURE_COLUMNS,
            "categories": CATEGORY_LABELS,
            "cutpoints": [10, 15],
            "cross_validation": category_forest_cv,
            "holdout": category_forest_holdout,
        },
        MODEL_DIR / "grade_g1_g2_category_classifier.joblib",
    )
    joblib.dump(
        final_scaler,
        MODEL_DIR / "grade_g1_g2_dl_scaler.joblib",
    )
    torch.save(
        final_network.state_dict(),
        MODEL_DIR / "grade_g1_g2_dl_state.pt",
    )

    metadata = {
        "dataset": "UCI Student Performance - Mathematics",
        "dataset_rows": int(len(data)),
        "features": FEATURE_COLUMNS,
        "target": TARGET_COLUMN,
        "grade_range": [0, 20],
        "random_state": RANDOM_STATE,
        "holdout": {
            "test_size": 0.2,
            "random_state": RANDOM_STATE,
            "dummy_regressor": dummy_holdout_metrics,
            "random_forest": forest_metrics,
            "deep_learning": network_metrics,
        },
        "performance_categories": {
            "labels": CATEGORY_LABELS,
            "boundaries": "0-9, 10-14, and 15-20 on the UCI 0-20 G3 scale",
            "classification_cv": {
                "method": "5-fold stratified CV on the training partition only",
                "dummy_classifier": category_dummy_cv,
                "random_forest": category_forest_cv,
            },
            "classification_holdout": {
                "dummy_classifier": category_dummy_holdout,
                "random_forest": category_forest_holdout,
            },
        },
        "cross_validation": {
            "method": "5-fold shuffled KFold on the training split only",
            "random_state": RANDOM_STATE,
            "dummy_regressor": dummy_cv_metrics,
            "random_forest": forest_cv_metrics,
            "deep_learning": network_cv_metrics,
        },
        "deep_learning": {
            "architecture": [2, 64, 32, 1],
            "epochs": EPOCHS,
            "optimizer": "Adam",
            "learning_rate": 0.001,
        },
        "artifacts": [
            "grade_g1_g2_random_forest.joblib",
            "grade_g1_g2_category_classifier.joblib",
            "grade_g1_g2_dl_state.pt",
            "grade_g1_g2_dl_scaler.joblib",
        ],
        "scope": (
            "Research demonstration only. Uses user-entered UCI Mathematics "
            "period grades; does not read or predict from SmartEducation "
            "academic records and is not validated for other cohorts or subjects."
        ),
    }
    (MODEL_DIR / "grade_g1_g2_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n",
        encoding="utf-8",
    )

    print("Random Forest holdout metrics:", forest_metrics)
    print("Dummy Regressor holdout metrics:", dummy_holdout_metrics)
    print("Random Forest training-only CV metrics:", forest_cv_metrics)
    print("Deep Learning training-only CV metrics:", network_cv_metrics)
    print("Deep Learning holdout metrics:", network_metrics)
    print("G1/G2 category DummyClassifier CV:", category_dummy_cv)
    print("G1/G2 category Random Forest CV:", category_forest_cv)
    print("G1/G2 category Random Forest holdout:", category_forest_holdout)
    print("Saved inference artifacts to:", MODEL_DIR)


if __name__ == "__main__":
    main()
