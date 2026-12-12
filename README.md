# Intégration MLOps complète — Pipeline Iris

**Exercice 4 · Chapitre 4 : DVC — Données et modèles**  
**ENSET Mohammedia · Master Systèmes Distribués et Intelligence Artificielle (SDIA)**  
**Réalisé par :** Wijdane AARROUB  
**Encadré par :** Pr. Soufiane HAMIDA  
**Année universitaire :** 2026–2027

[![CI/CD](https://github.com/wijdane-ARB/ml-dvc-iris/actions/workflows/mlops-pipeline.yml/badge.svg?branch=main)](https://github.com/wijdane-ARB/ml-dvc-iris/actions/workflows/mlops-pipeline.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB)
![DVC](https://img.shields.io/badge/DVC-3.63.0-945DD6)
![Docker](https://img.shields.io/badge/Docker-Containerisation-2496ED)
![Backblaze B2](https://img.shields.io/badge/Stockage-Backblaze%20B2-E21E29)

## Présentation

Ce projet implémente une chaîne MLOps reproductible pour la classification des fleurs Iris à l'aide d'un modèle Random Forest. Il prolonge les ateliers de versionnement des données et des modèles avec DVC par une intégration de bout en bout : stockage objet distant, automatisation CI/CD, rapport de métriques, conteneurisation et promotion conditionnelle du meilleur modèle.

L'objectif est de séparer le code et les métadonnées, versionnés dans Git, des données et des modèles, versionnés avec DVC et stockés sur Backblaze B2. La validation d'une Pull Request permet de comparer les performances avant publication du modèle de production sur GitHub Container Registry (GHCR).

**Résultat final observé :** 96,67 % d'accuracy sur le jeu de test et 99,33 % sur l'ensemble des données, avec `max_depth=4`. L'image de production a été publiée et le modèle qu'elle embarque a été chargé avec succès.

## Objectifs de l'exercice

| Exigence | Réalisation |
|---|---|
| GitHub Actions + DVC + CML | Workflow automatisé et commentaire CML dans la Pull Request |
| Docker | Construction et exécution du pipeline dans un conteneur Linux |
| Backblaze B2 | Bucket privé, clé restreinte, synchronisation et restauration des artefacts |
| Test end-to-end | Branche expérimentale, Pull Request, fusion et exécution sur `main` |
| Déploiement automatique | Promotion conditionnelle, rejet d'un modèle moins performant et publication GHCR |

## Architecture

```mermaid
flowchart TD
    Local[Poste local / PowerShell] -->|git push| GitHub[GitHub : code et métadonnées DVC]
    Local <-->|dvc push / dvc pull| B2[Backblaze B2 : données et modèles]
    GitHub --> CI[GitHub Actions]
    B2 -->|dvc pull| CI
    CI --> P[prepare]
    P --> T[train]
    T --> E[evaluate]
    E --> D[deploy : comparaison des accuracies]
    D --> CML[Rapport CML]
    CML -->|Pull Request| PR[Commentaire de métriques]
    D -->|main uniquement| Sync[dvc push puis git push]
    Sync --> B2
    Sync --> GHCR[GHCR : iris-production:latest]
    GHCR --> Runtime[Chargement du modèle de production]
```

### Technologies

| Outil | Rôle |
|---|---|
| Python 3.11 / pandas | Préparation et traitement des données |
| scikit-learn / joblib | Entraînement, évaluation et sérialisation du Random Forest |
| Git / GitHub | Versionnement du code et collaboration |
| DVC 3.63.0 avec support S3 | Versionnement des artefacts, dépendances et reproductibilité |
| Backblaze B2 | Stockage distant compatible S3 |
| GitHub Actions | Orchestration des jobs CI/CD |
| CML | Génération et publication des métriques dans les PR |
| Docker / GHCR | Construction, distribution et chargement du modèle de production |

## Structure du projet

```text
ml-dvc-iris/
├── .dvc/
│   ├── config
│   └── .gitignore
├── .github/workflows/
│   └── mlops-pipeline.yml
├── data/
│   ├── iris.csv.dvc
│   ├── iris.csv                  # restauré par DVC
│   └── iris_preprocessed.csv     # restauré / généré par DVC
├── scripts/
│   ├── download_iris.py
│   ├── preprocess.py
│   ├── deploy.py
│   └── generate_cml_report.py
├── src/
│   ├── train.py
│   └── evaluate.py
├── models/
│   ├── random_forest.pkl         # artefact DVC
│   └── production_model.pkl      # meilleur modèle, artefact DVC
├── metrics/
│   ├── train_metrics.json
│   ├── eval_metrics.json
│   ├── feature_importances.json
│   ├── class_metrics.json
│   └── best_metrics.json
├── reports/                     # rapport CML généré localement
├── dvc.yaml
├── dvc.lock
├── params.yaml
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .gitattributes
└── README.md
```

## Installation et reproduction locale

### 1. Prérequis

- Git, Python 3.11 et Docker Desktop (moteur Linux pour les tests Docker).
- Accès autorisé au bucket privé Backblaze B2 pour récupérer les artefacts DVC. Un clone public du dépôt ne donne pas automatiquement accès au bucket.

### 2. Cloner et installer les dépendances (Windows PowerShell)

```powershell
git clone https://github.com/wijdane-ARB/ml-dvc-iris.git
cd ml-dvc-iris
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
dvc --version
```

### 3. Configurer l'accès Backblaze B2

Le remote `b2remote` est déjà déclaré dans `.dvc/config`. La configuration du projet est la suivante :

| Paramètre | Valeur |
|---|---|
| Remote | `b2remote` |
| URL | `s3://mlops-dvc-aarroub-2026/dvc-storage/iris` |
| Endpoint | `https://s3.us-east-005.backblazeb2.com` |
| Région | `us-east-005` |

Les identifiants d'une clé d'application autorisée sont fournis uniquement à l'exécution, au moyen d'invites masquées :

```powershell
$env:AWS_ACCESS_KEY_ID = [System.Net.NetworkCredential]::new("", (Read-Host "keyID" -AsSecureString)).Password.Trim()
$env:AWS_SECRET_ACCESS_KEY = [System.Net.NetworkCredential]::new("", (Read-Host "applicationKey" -AsSecureString)).Password.Trim()
$env:AWS_DEFAULT_REGION = "us-east-005"
$env:AWS_REQUEST_CHECKSUM_CALCULATION = "when_required"
$env:AWS_RESPONSE_CHECKSUM_VALIDATION = "when_required"
$env:AWS_EC2_METADATA_DISABLED = "true"
```

Pour un autre bucket, adapter l'URL, l'endpoint et la région, et utiliser sa propre clé d'application. Ne jamais utiliser la clé maître ni publier les identifiants.

### 4. Récupérer et exécuter le pipeline

```powershell
dvc pull
dvc repro
dvc status
dvc dag
dvc metrics show
python scripts/generate_cml_report.py
```

Le rapport Markdown généré est disponible dans `reports/cml_report.md`. Lorsque les dépendances et les sorties correspondent déjà au fichier `dvc.lock`, DVC ignore les stages inchangés : ce comportement est normal.

Pour vérifier la synchronisation distante (avec accès autorisé) :

```powershell
dvc status -c
```

Un collaborateur sans accès au bucket peut consulter le code et les métriques versionnées, ou utiliser l'image GHCR si son accès au paquet le permet.

## Pipeline DVC

```mermaid
flowchart TD
    A[data/iris.csv.dvc] --> B[prepare]
    B --> C[train]
    B --> D[evaluate]
    C --> D
    C --> E[deploy]
    D --> E
    E --> F[production_model.pkl + best_metrics.json]
```

| Stage | Fonction | Sorties principales |
|---|---|---|
| `prepare` | Prétraiter le dataset Iris | `iris_preprocessed.csv` |
| `train` | Entraîner le Random Forest avec `params.yaml` | `random_forest.pkl`, accuracy test, importances |
| `evaluate` | Évaluer le modèle sur les données complètes | accuracy globale, métriques par classe |
| `deploy` | Comparer le candidat au meilleur modèle connu | `production_model.pkl`, `best_metrics.json` |

Les artefacts binaires et les données sont mis en cache par DVC. Les fichiers JSON de métriques sont conservés dans Git (`cache: false`). Les objets stockés dans B2 sont adressés par leur contenu : des fichiers identiques peuvent partager la même empreinte MD5 et ne nécessitent pas de stockage en double.

## Déploiement automatique et non-régression

Le script `scripts/deploy.py` compare `accuracy_full_data` à `best_accuracy_full_data` :

- Si la nouvelle accuracy est strictement supérieure, le modèle candidat remplace le modèle de production et les meilleures métriques sont actualisées.
- Si elle est inférieure ou égale, le modèle de production est conservé.

L'option `persist: true` est déclarée sur les deux sorties du stage `deploy` pour empêcher DVC de supprimer l'état de production avant la comparaison. Lors du test de non-régression, le candidat `max_depth=2` a été refusé et l'empreinte SHA256 du modèle de production est restée identique.

## CI/CD : GitHub Actions et CML

Le fichier `.github/workflows/mlops-pipeline.yml` définit deux jobs :

| Job | Pull Request interne | Push sur `main` |
|---|---|---|
| `run-pipeline` | Installation, `dvc pull`, `dvc repro`, rapport et commentaire CML | Installation, reproduction, résumé CML, commit des métadonnées, `dvc push`, puis `git push` |
| `build-and-push-image` | Ignoré | Récupération du modèle de production, construction et publication GHCR |

Les secrets de dépôt nécessaires sont `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` et `AWS_DEFAULT_REGION`. Le `GITHUB_TOKEN` fourni par GitHub permet les opérations autorisées du workflow et la publication du paquet. Les PR provenant de forks ne sont pas exécutées par le job authentifié.

Le `dvc push` précède le `git push` du bot afin que les artefacts référencés par le nouveau `dvc.lock` soient disponibles avant publication des métadonnées. Le message du commit automatique contient `[skip ci]`.

**Preuves d'exécution :**

- [Pull Request #1 — Test end-to-end et rapport CML](https://github.com/wijdane-ARB/ml-dvc-iris/pull/1)
- [Workflow final sur main — exécution réussie](https://github.com/wijdane-ARB/ml-dvc-iris/actions/runs/49000915283)

## Docker

### Reproduire le pipeline dans un conteneur

Avec les variables Backblaze définies dans le terminal :

```powershell
docker build -t ml-dvc-iris:latest .
docker run --rm -e AWS_ACCESS_KEY_ID -e AWS_SECRET_ACCESS_KEY -e AWS_DEFAULT_REGION ml-dvc-iris:latest
```

L'image utilise Python 3.11 Slim et DVC en mode `no_scm`, sans copier le dépôt Git ni le cache DVC. La commande par défaut exécute `dvc pull && dvc repro`. Les identifiants sont transmis au conteneur uniquement à l'exécution et ne sont pas intégrés au Dockerfile.

### Récupérer le modèle final publié sur GHCR

```powershell
docker pull ghcr.io/wijdane-arb/ml-dvc-iris/iris-production:latest

docker run --rm ghcr.io/wijdane-arb/ml-dvc-iris/iris-production:latest python -c "import joblib; m=joblib.load('models/production_model.pkl'); print(m)"
```

Résultat observé :

```text
RandomForestClassifier(max_depth=4, random_state=42)
```

Cette commande remplace le point d'exécution par défaut et charge directement le modèle embarqué, sans fournir les identifiants B2. Elle ne constitue pas un serveur de prédiction HTTP. Si le registre refuse l'accès, il faut disposer d'une autorisation de lecture du paquet GHCR.

## Résultats expérimentaux

Le dataset Iris contient 150 observations réparties en trois classes. Le split de test est de 20 %, avec `random_state=42` et `n_estimators=100` pour les trois expériences.

| `max_depth` | Accuracy test | Accuracy données complètes | Décision |
|---:|---:|---:|---|
| 5 | 93,33 % | 98,67 % | Première promotion |
| 2 | 90,00 % | 96,00 % | Rejet (non-régression) |
| **4** | **96,67 %** | **99,33 %** | **Nouvelle production** |

### Métriques finales par classe (données complètes)

| Classe | Précision | Rappel | F1-score | Support |
|---|---:|---:|---:|---:|
| 0 — Setosa | 1,000 | 1,000 | 1,000 | 50 |
| 1 — Versicolor | 1,000 | 0,980 | 0,990 | 50 |
| 2 — Virginica | 0,980 | 1,000 | 0,990 | 50 |

### Importances finales des variables

| Variable | Importance |
|---|---:|
| Longueur du sépale | 11,56 % |
| Largeur du sépale | 1,08 % |
| Longueur du pétale | 43,77 % |
| Largeur du pétale | 43,59 % |

Les deux caractéristiques du pétale concentrent 87,36 % de l'importance totale selon le modèle. Le score de 99,33 % est calculé sur l'ensemble du dataset, y compris les observations d'entraînement : il sert au mécanisme de promotion demandé par le TP et ne représente pas une estimation indépendante de la généralisation. Le score de test doit également être interprété avec prudence, puisque plusieurs hyperparamètres ont été comparés sur le même split. Un jeu de validation indépendant et un test final séparé seraient préférables en production réelle.

## Sécurité et bonnes pratiques

- Bucket privé, clé d'application restreinte au bucket et au préfixe `dvc-storage/` ; permission de listage ajoutée lors du dépannage.
- Aucun identifiant ne doit être stocké dans Git, les captures d'écran, les logs ou les couches Docker. Les secrets GitHub sont séparés du code.
- `.dvc/config.local`, fichiers d'environnement sensibles, caches et captures sont exclus du contexte Docker.
- Les fichiers de métriques et le `dvc.lock` sont versionnés dans Git ; les données et modèles sont stockés sur B2.
- Seuls les résultats validés sur `main` sont publiés sur GHCR par le workflow.
- Après une fuite de clé, révoquer immédiatement la clé concernée et la remplacer. Masquer les informations confidentielles dans toute documentation.

## Difficultés rencontrées

| Incident | Correction / constat |
|---|---|
| `AWS_SECRET_ACCESS_KEY` absent | Définition des deux variables d'authentification |
| `SignatureDoesNotMatch` / `InvalidAccessKeyId` | Saisie masquée d'une paire cohérente, contrôle des longueurs et suppression des espaces parasites |
| HTTP 403 dans GitHub Actions | Recréation de la clé restreinte avec permission supplémentaire de listage et mise à jour des secrets ; exécution suivante réussie |
| Moteur Docker indisponible | Démarrage de Docker Desktop depuis son emplacement d'installation utilisateur |
| Écarts DVC entre Windows et Linux | Normalisation des fins de ligne CRLF vers LF et nouvelle vérification DVC |

## Documentation et validation

Le rapport académique en français et les captures numérotées accompagnent la remise du TP. Ils documentent les configurations, les tests, les incidents, les réponses aux quatre questions théoriques et la publication finale du modèle. Les captures contenant des identifiants exposés sont exclues.

La chaîne CI/CD après fusion, le téléchargement de l'image GHCR et le chargement du modèle final ont été validés le 12 décembre 2026. La synchronisation locale après cette dernière fusion reste à vérifier : il faut récupérer la dernière version de `main` et ses artefacts DVC après avoir préservé les éventuelles modifications locales.

## Auteur et références

**Wijdane AARROUB** — Master SDIA, ENSET Mohammedia.  
Projet pédagogique réalisé dans le cadre du module MLOps du Pr. Soufiane HAMIDA.

- [Dépôt du projet](https://github.com/wijdane-ARB/ml-dvc-iris)
- [Documentation DVC](https://dvc.org/doc)
- [Documentation GitHub Actions](https://docs.github.com/en/actions)
- [Documentation CML](https://cml.dev/)
- [Documentation Docker](https://docs.docker.com/)
- [Documentation Backblaze B2](https://www.backblaze.com/docs/cloud-storage)
