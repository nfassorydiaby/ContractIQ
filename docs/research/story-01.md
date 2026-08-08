# Recherche — story-01 : Modèle de données de base

## Story (rappel)
Tables `users` et `documents` avec migrations versionnées (Alembic),
extension `pgvector` activée, tests d'intégration vérifiant la création
des tables. Dépend de : (aucune). Cf. `docs/stories.md`.

Décision actée en `/fd-stories-review` : cloisonnement strictement
individuel (un document appartient à un seul utilisateur, pas de partage
d'organisation) — impacte directement le schéma `documents.owner_id`.

## Existant
- `backend/app/` : scaffold FastAPI minimal (`main.py` avec `/health`,
  `config.py` avec `pydantic-settings`). Aucune couche base de données.
- `backend/pyproject.toml` : dépendances actuelles limitées à `fastapi`,
  `uvicorn`, `pydantic-settings` (+ dev : `ruff`, `mypy`, `pytest`,
  `httpx`). Aucun driver DB, aucun ORM, aucun outil de migration.
- `docker-compose.yml` : service `db` déjà défini sur l'image
  `pgvector/pgvector:pg16` (extension disponible au niveau OS de l'image,
  mais pas encore activée dans une base via `CREATE EXTENSION`), avec
  volume persistant et healthcheck.
- `.env.example` (racine et `backend/`) : `DATABASE_URL` déjà anticipé en
  commentaire au format `postgresql+asyncpg://...` — le choix d'un
  driver asynchrone semble déjà présumé par le scaffold initial.
- `.github/workflows/ci.yml` : job `backend` exécute `ruff` + `pytest`
  sans service Postgres — aucun test nécessitant une vraie base ne peut
  tourner en CI dans l'état actuel.
- Aucun test DB existant ; `pytest` configuré (`testpaths = ["tests"]`)
  mais sans fixture de base de données.

## Manques à combler par cette story
- Driver PostgreSQL + ORM
- Outil de migration (Alembic, explicitement exigé par le critère
  d'acceptation)
- Modèles `User` et `Document`
- Migration activant l'extension `pgvector`
  (`CREATE EXTENSION IF NOT EXISTS vector`)
- Gestion de la session DB dans FastAPI (dependency injection, cycle de
  vie de l'engine)
- Une base de test et un moyen de la fournir en local et en CI
- Représentation du champ `documents.status` (valeurs `pending` /
  `indexed` / `failed` introduites progressivement, `pending` seul
  nécessaire ici)

## Options d'implémentation

### 1. Driver / ORM
- **Option A — SQLAlchemy 2.0 (async) + asyncpg (recommandé)**
  Standard pour FastAPI + Postgres, intégration native avec Alembic,
  typage cohérent avec `mypy strict = true` déjà activé, et compatible
  avec l'extension `pgvector` (types SQLAlchemy dédiés) dès story-06.
- **Option B — psycopg3 brut + SQL à la main**
  Contrôle total mais aucune valeur ajoutée ici (schéma relationnel
  simple), et complique l'autogénération de migrations Alembic qui
  s'appuie normalement sur des modèles déclaratifs.
- → **Recommandation : Option A**, driver `asyncpg`, ORM
  `SQLAlchemy 2.0` (dernière version stable : 2.0.51).

### 2. Migrations
- Alembic (dernière version stable : 1.18.5) est exigé par le critère
  d'acceptation. Utiliser le template async natif d'Alembic
  (`alembic init -t async`) pour rester cohérent avec un engine async de
  bout en bout.
- Une seule révision initiale suffit : activer l'extension `vector`,
  créer `users`, créer `documents`.
- Alternative rejetée : `Base.metadata.create_all()` sans Alembic — le
  critère d'acceptation exige explicitement des migrations versionnées,
  et story-06 aura besoin d'ajouter une table `embeddings` de façon
  incrémentale.

### 3. Activation de pgvector
- L'image `pgvector/pgvector:pg16` fournit déjà le binaire de
  l'extension ; il reste à exécuter `CREATE EXTENSION IF NOT EXISTS
  vector;` sur la base applicative. Le plus propre est de le faire dans
  la première migration Alembic (`op.execute(...)`), pas dans le code
  applicatif, pour que ce soit versionné et rejouable sur tout
  environnement.
- Le package Python `pgvector` (types SQLAlchemy `Vector`) n'est utile
  qu'à partir de story-06 (table `embeddings`). → **Différer son ajout à
  story-06** pour ne pas coder au-delà du périmètre de story-01.

### 4. Stratégie de test d'intégration
- **Option A — Base de test dédiée sur le service `db` du
  docker-compose existant** (`contractiq_test`), pilotée par une
  `DATABASE_URL` de test.
  Avantage : cohérent avec l'infra déjà en place, pas de nouvelle
  dépendance.
  Nécessite d'ajouter un service Postgres (image `pgvector/pgvector:pg16`)
  au job `backend` de `.github/workflows/ci.yml`, sinon les tests
  d'intégration ne tournent qu'en local.
- **Option B — Testcontainers** (`testcontainers[postgres]`) : conteneur
  Postgres éphémère par run de tests, isolation maximale, mais nouvelle
  dépendance et temps de démarrage supplémentaire en CI.
- → **Recommandation : Option A**, avec mise à jour du workflow CI dans
  le plan (sinon le critère d'acceptation « tests d'intégration » ne sera
  vérifié qu'en local, jamais en CI).

### 5. Champ `documents.status`
- **Option A — `sa.Enum("pending", "indexed", "failed", ...)`** : typé,
  explicite, cohérent avec `mypy strict`.
- **Option B — `String` + contrainte `CHECK`** : plus permissif, moins
  de sécurité de typage côté Python.
- → **Recommandation : Option A**, valeur par défaut `pending` à la
  création (les transitions `indexed`/`failed` sont posées par story-06,
  qui ne touchera donc que la logique applicative, pas le schéma).

## Risques
- **Incohérence sync/async** : le reste du projet (chat streaming SSE,
  agent LangGraph) sera async ; choisir un driver sync maintenant créerait
  une dette pour toutes les stories suivantes. → Trancher async dès
  cette story.
- **CI sans Postgres** : sans service Postgres dans
  `.github/workflows/ci.yml`, le critère « tests d'intégration » ne serait
  vérifié qu'en local — gate qualité contournable. À corriger dans le
  plan.
- **Débordement de périmètre** : risque d'anticiper des colonnes pensées
  pour l'agent (résumé, score) ou pour l'ingestion (chunks) dès
  story-01. Le périmètre reste strictement `users` + `documents` +
  extension `vector`.
- **Secrets** : `DATABASE_URL` doit rester dans `.env` (déjà gitignored),
  jamais commité avec un mot de passe réel — cohérent avec
  `.env.example` déjà en place.

## Recommandation
- SQLAlchemy 2.0 (async) + `asyncpg` comme driver/ORM.
- Alembic (template async), une révision initiale : extension `vector` +
  tables `users` et `documents`.
- `documents.status` en `Enum` SQLAlchemy, défaut `pending`.
- Tests d'intégration sur une base `contractiq_test` via le service
  Postgres du docker-compose existant, et ajout d'un service Postgres au
  job `backend` de la CI.
- Le package Python `pgvector` est différé à story-06.

Suite recommandée : `/fd-plan story-01`.
