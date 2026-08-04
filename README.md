# ContractIQ

Assistant IA de gestion et d'analyse de documents contractuels : upload de
documents, indexation RAG, questions en langage naturel, détection de
clauses à risque.

Ce dépôt suit la méthode [flash-dev](AGENTS.md) : aucune fonctionnalité
n'est codée hors du pipeline `/fd-*`. Ce socle ne contient donc aucune
logique métier — seulement la structure de base.

## Stack

- **Backend** : Python 3.12 / FastAPI (`backend/`)
- **Frontend** : Angular (`frontend/`)
- **Base de données** : PostgreSQL + pgvector
- **Orchestration locale** : Docker Compose

## Démarrage

### Backend

```bash
cd backend
uv venv .venv
uv pip install -p .venv -e ".[dev]"
cp .env.example .env
.venv/bin/uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm ci
npx ng serve
```

### Tout via Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

## Qualité

| Cible | Lint | Tests |
|---|---|---|
| `backend/` | `ruff check .` | `pytest` |
| `frontend/` | `ng lint` | `ng test` |

La CI (`.github/workflows/ci.yml`) exécute ces commandes sur chaque push
et pull request, avec un scan de secrets (gitleaks) en plus.

## Prochaines étapes

Le socle est posé. Les fonctionnalités suivent le cycle flash-dev :

```
/fd-prd → /fd-stories → (par story) /fd-research → /fd-plan → /fd-execute → ...
```

Voir `/fd-help` pour la carte complète du pipeline.
