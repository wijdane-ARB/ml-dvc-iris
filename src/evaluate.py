import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support


def main():
    df = pd.read_csv("data/iris_preprocessed.csv")
    X = df.drop(columns="target")
    y = df["target"]
    model = joblib.load("models/random_forest.pkl")
    predictions = model.predict(X)
    accuracy = float(accuracy_score(y, predictions))
    labels = sorted(y.unique())
    precision, recall, f1, support = precision_recall_fscore_support(
        y, predictions, labels=labels, zero_division=0
    )
    class_metrics = [
        {"class": int(label), "precision": float(p), "recall": float(r),
         "f1": float(f), "support": int(s)}
        for label, p, r, f, s in zip(labels, precision, recall, f1, support)
    ]
    Path("metrics").mkdir(exist_ok=True)
    Path("metrics/eval_metrics.json").write_text(
        json.dumps({"accuracy_full_data": accuracy}, indent=4) + "\n", encoding="utf-8"
    )
    Path("metrics/class_metrics.json").write_text(
        json.dumps(class_metrics, indent=4) + "\n", encoding="utf-8"
    )
    print(f"Accuracy (donnees completes): {accuracy:.4f}")


if __name__ == "__main__":
    main()
