# PRD — ContractIQ

## Problème
Les organisations qui gèrent un volume important de documents contractuels
(contrats fournisseurs, conventions inter-organismes, avenants...) peinent
à en extraire rapidement l'information utile : retrouver une clause
précise, vérifier une date de résiliation ou de renouvellement, repérer
une clause à risque, ou simplement répondre à « que dit ce contrat sur
X ? » exige aujourd'hui une relecture manuelle longue et sujette à
l'erreur. Ce besoin est particulièrement fort pour les équipes qui suivent
des dizaines ou centaines de documents sans outillage dédié (tableurs,
dossiers partagés, mémoire individuelle).

ContractIQ répond à ce problème avec un assistant IA qui indexe les
documents contractuels et permet de les interroger en langage naturel,
d'obtenir des résumés sourcés, et d'être alerté sur les clauses à
risque — sans dépendre d'une relecture manuelle exhaustive.

## Utilisateurs cibles
- **Gestionnaire de contrats / conventions** (persona principal) : suit un
  portefeuille de documents, doit répondre rapidement à des questions
  (« quelle est la clause de résiliation ? », « quand ce contrat
  expire-t-il ? ») et être alerté des clauses à risque.
- **Juriste / responsable conformité** : vérifie la cohérence
  contractuelle, recherche des clauses spécifiques à travers plusieurs
  documents.
- **Administrateur** : gère les comptes utilisateurs et l'accès aux
  documents de son organisation.

Plusieurs utilisateurs coexistent (authentification, comptes
individuels) ; la gestion fine des rôles/permissions multi-équipe est
hors scope V1 (voir Périmètre).

## Périmètre

### Inclus (V1)
- Authentification (inscription/connexion, JWT + refresh token)
- Upload et gestion des documents contractuels (PDF/DOCX) : liste, détail,
  suppression
- Pipeline d'ingestion : parsing, découpage en chunks, génération
  d'embeddings, indexation (PostgreSQL + pgvector)
- Chat conversationnel en langage naturel sur les documents, avec
  réponses sourcées (RAG)
- Agent d'analyse multi-étapes : résumé automatique, extraction des
  clauses clés (résiliation, renouvellement, pénalités...), score de
  risque
- Dashboard listant les documents, leur score de risque et les alertes
  associées
- Sécurité de base : validation des entrées, hashing des mots de passe
  (argon2), atténuation de l'injection de prompt, rate limiting, gestion
  des secrets via variables d'environnement

### Explicitement hors scope (V1)
- Gestion fine des rôles/permissions multi-équipe (partage sélectif de
  documents entre utilisateurs)
- Signature électronique ou modification des contrats
- Intégrations tierces (GED, ERP, CRM, DocuSign, etc.)
- Notifications par email/SMS pour les alertes (visibles uniquement dans
  le dashboard)
- Support multi-langue de l'interface (français uniquement)
- Formats autres que PDF/DOCX (pas d'OCR sur documents scannés)

## Contraintes
- **Stack imposée** : backend Python/FastAPI, frontend Angular,
  PostgreSQL + extension pgvector, orchestration RAG/agent via
  LangChain/LangGraph, conteneurisation Docker/Docker Compose.
- **Données** : uniquement des contrats synthétiques ou anonymisés pour
  le développement, les tests et la démo — aucune donnée réelle
  d'organisation ou de client ne doit transiter dans le projet.
- **Équipe** : développement en solo, sans revue de code externe — la
  rigueur passe par le pipeline flash-dev (clean code, sécurité, tests) à
  chaque story.
- **LLM** : dépendance à une API LLM externe (Anthropic/OpenAI) —
  nécessite une gestion de clé API sécurisée et une attention aux coûts
  d'appel.
- **Délai** : format sprint court, ce qui impose un scope V1 resserré
  malgré le périmètre « cycle complet » retenu.

## Métriques de succès
*(proposées — à confirmer, voir zones floues ci-dessous)*
- Démo bout-en-bout fonctionnelle : upload → indexation → question en
  langage naturel → réponse sourcée → rapport d'analyse (résumé +
  clauses + score de risque).
- Zéro donnée réelle/sensible dans le dépôt ou la démo.
- Checklist sécurité de base (OWASP pertinent) documentée et respectée.
- 100% des stories passent les gates flash-dev (clean-code,
  security-review, tests) avant ship.

## Zones encore floues
- Métriques de succès quantifiées (temps de réponse acceptable du chat,
  précision attendue de l'extraction de clauses) — non définies,
  proposition ci-dessus à valider.
- Environnement de déploiement cible pour une démo publique (Render,
  Railway, VPS...) — non tranché, bloque `story-15` (voir
  `docs/stories.md`).
- Liste précise des types de clauses « à risque » à détecter
  (résiliation, pénalités, exclusivité...) — liste de départ fixée dans
  `story-11`, à confirmer/étendre lors du `/fd-research` de cette story.

Résolu lors de `/fd-stories-review` : cloisonnement strictement individuel
des documents (chaque utilisateur ne voit que ses propres documents,
pas de partage d'organisation en V1). Reflété dans le modèle de données
de `story-01` et les contrôles d'accès de `story-04`, `story-07` et
`story-08`.
