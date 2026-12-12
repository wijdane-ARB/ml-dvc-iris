import json
from pathlib import Path

import joblib
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


def main():
    df = pd.read_csv("data/iris_preprocessed.csv")
    X = df.drop(columns="target")
    y = df["target"]
    with open("params.yaml", encoding="utf-8") as f:
        params = yaml.safe_load(f)["train"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=params["test_size"],
        random_state=params["random_state"], stratify=y,
    )
    model = RandomForestClassifier(
        n_estimators=params["n_estimators"],
        max_depth=params["max_depth"],
        random_state=params["random_state"],
    )
    model.fit(X_train, y_train)
    accuracy = float(accuracy_score(y_test, model.predict(X_test)))

    Path("models").mkdir(exist_ok=True)
    Path("metrics").mkdir(exist_ok=True)
    joblib.dump(model, "models/random_forest.pkl")
    Path("metrics/train_metrics.json").write_text(
        json.dumps({"accuracy_test": accuracy}, indent=4) + "\n", encoding="utf-8"
    )
    importances = [
        {"feature": feature, "importance": float(value)}
        for feature, value in zip(X.columns, model.feature_importances_)
    ]
    Path("metrics/feature_importances.json").write_text(
        json.dumps(importances, indent=4) + "\n", encoding="utf-8"
    )
    print(f"Accuracy (test): {accuracy:.4f}")


if __name__ == "__main__":
    main()
