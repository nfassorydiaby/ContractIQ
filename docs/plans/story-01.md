# Plan — story-01

validated: yes

## Objectif
Poser le schéma de données de base (`users`, `documents`) via des
migrations Alembic versionnées, avec l'extension `pgvector` activée sur
la base PostgreSQL, et le vérifier par des tests d'intégration exécutés
en local et en CI.

Pas d'impact visible (aucune API exposée, aucune UI) — `/fd-design`
n'est pas requis pour cette story.

## Étapes
1. Ajouter les dépendances backend : `sqlalchemy>=2.0`, `asyncpg>=0.31`,
   `alembic>=1.18` (dépendances principales) dans `backend/pyproject.toml`.
2. Étendre `backend/app/config.py` (`Settings`) avec `database_url`
   (défaut pointant vers le service `db` du docker-compose) et
   décommenter/documenter `DATABASE_URL` dans `backend/.env.example`.
3. Créer `backend/app/db.py` : engine async SQLAlchemy, `sessionmaker`
   async, `Base` déclarative, et une dépendance FastAPI `get_session`
   (non branchée sur une route dans cette story — juste la fondation).
4. Créer `backend/app/models.py` : modèles `User` (id, email unique,
   hashed_password, created_at) et `Document` (id, owner_id → FK
   `users.id`, filename, storage_path, status, created_at), avec
   `DocumentStatus` en `Enum` Python (`pending`, `indexed`, `failed`),
   valeur par défaut `pending`.
5. Initialiser Alembic avec le template async (`alembic init -t async
   alembic`) à la racine de `backend/`. Configurer `alembic/env.py` pour
   lire `settings.database_url` et cibler `Base.metadata` (import depuis
   `app.db` / `app.models`).
6. Écrire la révision initiale (`alembic revision -m "initial schema"`,
   éditée manuellement plutôt qu'autogénérée pour contrôler le contenu) :
   - `op.execute("CREATE EXTENSION IF NOT EXISTS vector")`
   - création de `users`
   - création de `documents` (avec FK `owner_id` → `users.id`)
7. Ajouter un service `postgres` (image `pgvector/pgvector:pg16`) au job
   `backend` de `.github/workflows/ci.yml`, avec les variables d'env
   nécessaires et une étape `alembic upgrade head` avant `pytest`.
8. Ajouter `backend/tests/conftest.py` : fixture qui pointe vers une base
   `contractiq_test` (variable d'env dédiée), applique les migrations une
   fois pour la session de tests, et fournit une session SQLAlchemy par
   test avec nettoyage entre les tests.
9. Ajouter `backend/tests/test_models.py` couvrant les critères
   d'acceptation : tables `users`/`documents` présentes avec les bonnes
   colonnes, extension `vector` active, insertion `user` + `document`
   liés réussie, contrainte d'unicité sur `users.email` respectée.
10. Mettre à jour `README.md` (section démarrage backend) pour inclure
    `alembic upgrade head` dans la séquence de démarrage local.
11. Vérifier localement : `ruff check .`, `ruff format --check .`,
    `mypy` (strict), `pytest` (avec `docker compose up -d db` lancé au
    préalable) — tout doit passer avant de proposer le plan à validation.

## Fichiers impactés
- `backend/pyproject.toml` (nouvelles dépendances)
- `backend/app/config.py` (nouveau champ `database_url`)
- `backend/.env.example` (variable `DATABASE_URL` documentée)
- `backend/app/db.py` (nouveau)
- `backend/app/models.py` (nouveau)
- `backend/alembic.ini`, `backend/alembic/env.py`,
  `backend/alembic/script.py.mako`,
  `backend/alembic/versions/<rev>_initial_schema.py` (nouveaux)
- `backend/tests/conftest.py` (nouveau)
- `backend/tests/test_models.py` (nouveau)
- `.github/workflows/ci.yml` (ajout service Postgres + étape migration
  au job `backend`)
- `README.md` (séquence de démarrage backend mise à jour)

## Tests prévus
- Migration `alembic upgrade head` s'applique sans erreur sur une base
  vierge.
- Tables `users` et `documents` existent avec les colonnes attendues
  (vérifié via l'inspecteur SQLAlchemy ou `information_schema`).
- `SELECT * FROM pg_extension WHERE extname = 'vector'` retourne une
  ligne après migration.
- Insertion d'un `user` puis d'un `document` rattaché (FK `owner_id`)
  réussit.
- Insertion de deux `users` avec le même email échoue (contrainte
  d'unicité).
- `ruff check`, `ruff format --check`, `mypy --strict` et `pytest`
  passent en local et en CI (job `backend` avec service Postgres).

## Risques / plan de repli
- **Alembic + engine async** : le pattern standard (`env.py` utilisant
  `asyncio.run` + `connection.run_sync(...)` sur un engine async) est
  documenté par Alembic mais plus délicat qu'un setup sync classique. Si
  des blocages apparaissent en exécution, repli : garder l'application en
  async mais faire tourner Alembic avec un engine sync dédié
  (`psycopg`/`psycopg2` uniquement pour les migrations) — pattern
  également courant et sans impact sur le code applicatif.
- **CI avec service Postgres mal configuré** (healthcheck, réseau) :
  ajouter une étape explicite `pg_isready` avant `alembic upgrade head`
  dans le workflow plutôt que de dépendre uniquement du `healthcheck` du
  service.
- **Débordement de périmètre** : risque d'ajouter des colonnes pensées
  pour l'ingestion (story-06) ou l'agent (story-10/11/12) par
  anticipation. Le schéma reste strictement `users` + `documents` +
  extension `vector` — toute colonne supplémentaire est refusée dans
  cette story.
- **Secrets** : `DATABASE_URL` reste dans `.env` (gitignored) ; seul
  `backend/.env.example` est versionné, avec un mot de passe placeholder
  générique, jamais une valeur réelle.
