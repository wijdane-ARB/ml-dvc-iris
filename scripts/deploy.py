import json
import shutil
from pathlib import Path


def main():
    eval_path = Path("metrics/eval_metrics.json")
    best_path = Path("metrics/best_metrics.json")
    model_path = Path("models/random_forest.pkl")
    prod_path = Path("models/production_model.pkl")

    current_acc = float(
        json.loads(eval_path.read_text())["accuracy_full_data"]
    )

    best_acc = -1.0

    if best_path.exists():
        best_acc = float(
            json.loads(best_path.read_text())["best_accuracy_full_data"]
        )

    print(f"Accuracy actuelle : {current_acc:.4f}")
    print(f"Meilleure accuracy precedente : {best_acc:.4f}")

    if current_acc > best_acc:
        shutil.copyfile(model_path, prod_path)

        best_path.write_text(json.dumps({
            "best_accuracy_full_data": current_acc,
            "source_eval_metrics": eval_path.as_posix(),
            "source_model": model_path.as_posix()
        }, indent=4))

        print("Nouveau meilleur modele detecte.")
        print("Modele de production mis a jour.")
    else:
        print("Accuracy non amelioree. Aucun deploiement effectue.")


if __name__ == "__main__":
    main()
