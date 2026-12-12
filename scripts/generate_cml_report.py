import json
from pathlib import Path


def load_json(path):
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    train = load_json("metrics/train_metrics.json")
    evaluation = load_json("metrics/eval_metrics.json")
    features = load_json("metrics/feature_importances.json")
    classes = load_json("metrics/class_metrics.json")
    best = load_json("metrics/best_metrics.json")

    lines = [
        "# Rapport CML - Pipeline Iris",
        "",
        "## Resume des metriques",
        "",
        "| Metrique | Valeur |",
        "|---|---:|",
        f"| Accuracy test | {train['accuracy_test']:.4f} |",
        f"| Accuracy full data | {evaluation['accuracy_full_data']:.4f} |",
        f"| Best production accuracy | {best['best_accuracy_full_data']:.4f} |",
        "",
        "## Importances des variables",
        "",
        "| Feature | Importance |",
        "|---|---:|"
    ]

    for item in features:
        lines.append(
            f"| {item['feature']} | {item['importance']:.4f} |"
        )

    lines.extend([
        "",
        "## F1-score par classe",
        "",
        "| Classe | Precision | Recall | F1 | Support |",
        "|---|---:|---:|---:|---:|"
    ])

    for cm in classes:
        lines.append(
            f"| {cm['class']} | {cm['precision']:.3f} | "
            f"{cm['recall']:.3f} | {cm['f1']:.3f} | "
            f"{cm['support']} |"
        )

    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    md_path = reports_dir / "cml_report.md"
    md_path.write_text(
        "\n".join(lines), encoding="utf-8"
    )

    print(f"Rapport CML genere dans {md_path}")


if __name__ == "__main__":
    main()
