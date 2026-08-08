# Stories

<!-- Une entrée par story. État possible :
     todo | researched | planned | validated | executed | tested |
     reviewed | secured | documented | shipped -->

## story-01 — Modèle de données de base
- État : executed
- Dépend de : (aucune)
- Description : En tant que développeur, je veux un schéma de base de
  données (users, documents) avec migrations versionnées, afin que les
  stories suivantes (auth, upload) reposent sur une fondation stable.
- Critères d'acceptation :
  - [ ] Tables `users` (id, email, hashed_password, created_at) et
    `documents` (id, owner_id, filename, storage_path, status,
    created_at) créées via un outil de migration (Alembic)
  - [ ] Migrations versionnées, applicables via une commande unique
    (`alembic upgrade head`)
  - [ ] Extension `pgvector` activée sur la base (préparation story-06)
  - [ ] Tests d'intégration vérifiant la création des tables sur une base
    de test

## story-02 — API d'authentification
- État : todo
- Dépend de : story-01
- Description : En tant qu'utilisateur, je veux créer un compte et me
  connecter, afin d'accéder à mes documents de façon sécurisée.
- Critères d'acceptation :
  - [ ] `POST /api/auth/register` crée un utilisateur avec mot de passe
    hashé (argon2)
  - [ ] `POST /api/auth/login` retourne un access token (JWT) et un
    refresh token
  - [ ] `POST /api/auth/refresh` renouvelle l'access token à partir d'un
    refresh token valide
  - [ ] Les endpoints protégés rejettent les requêtes sans token valide
    (401)
  - [ ] Mots de passe jamais loggés ni retournés en clair
  - [ ] Tests couvrant : inscription réussie, email déjà utilisé, login
    échoué, token invalide/expiré

## story-03 — UI authentification
- État : todo
- Dépend de : story-02
- Description : En tant qu'utilisateur, je veux m'inscrire et me
  connecter depuis l'interface, afin d'accéder à mon espace documents.
- Critères d'acceptation :
  - [ ] Pages Angular login et register avec formulaires réactifs et
    validation
  - [ ] Intercepteur HTTP qui attache le JWT aux requêtes et gère le
    rafraîchissement automatique
  - [ ] Guard de route qui redirige vers `/login` si non authentifié
  - [ ] Messages d'erreur clairs en cas d'échec (mauvais identifiants,
    email déjà pris)
  - [ ] Tests unitaires sur le guard et l'intercepteur

## story-04 — API gestion des documents
- État : todo
- Dépend de : story-02
- Description : En tant qu'utilisateur connecté, je veux uploader,
  lister, consulter et supprimer mes documents, afin de gérer mon
  portefeuille de contrats.
- Critères d'acceptation :
  - [ ] `POST /api/documents` accepte un upload PDF/DOCX, rejette les
    autres formats et les fichiers dépassant une taille maximale
    configurable (valeur par défaut proposée : 20 Mo)
  - [ ] `GET /api/documents` liste uniquement les documents de
    l'utilisateur authentifié
  - [ ] `GET /api/documents/{id}` retourne le détail, 403/404 si le
    document appartient à un autre utilisateur
  - [ ] `DELETE /api/documents/{id}` supprime le document et son fichier
    stocké
  - [ ] Validation stricte des entrées (type MIME, taille, nom de
    fichier)
  - [ ] Tests couvrant les cas nominaux et les accès interdits (autre
    utilisateur)

## story-05 — UI gestion des documents
- État : todo
- Dépend de : story-04
- Description : En tant qu'utilisateur, je veux voir la liste de mes
  documents et en uploader/supprimer depuis l'interface, afin de gérer
  mon portefeuille sans passer par l'API directement.
- Critères d'acceptation :
  - [ ] Page liste des documents avec statut d'indexation
  - [ ] Composant d'upload avec retour visuel (progression, erreur de
    format/taille)
  - [ ] Page détail d'un document
  - [ ] Action de suppression avec confirmation
  - [ ] Tests des composants (liste, upload, détail)

## story-06 — Pipeline d'ingestion & indexation
- État : todo
- Dépend de : story-04
- Description : En tant qu'utilisateur, je veux que mes documents
  uploadés soient automatiquement découpés et indexés, afin de pouvoir
  les interroger ensuite en langage naturel.
- Critères d'acceptation :
  - [ ] Parsing PDF et DOCX en texte brut
  - [ ] Découpage en chunks avec chevauchement configurable
  - [ ] Génération d'embeddings et stockage dans une table pgvector liée
    au document
  - [ ] Statut du document mis à jour (`pending` → `indexed` / `failed`)
    et visible via l'API
  - [ ] Gestion des erreurs de parsing sans interruption du service
    (document marqué `failed` avec message d'erreur)
  - [ ] Tests sur des documents synthétiques (fixtures), couvrant succès
    et échec de parsing

## story-07 — API de recherche sémantique
- État : todo
- Dépend de : story-06
- Description : En tant que système, je veux retrouver les passages les
  plus pertinents des documents d'un utilisateur pour une requête donnée,
  afin d'alimenter le chat et l'agent d'analyse.
- Critères d'acceptation :
  - [ ] Service de retrieval qui prend une requête + scope (document(s),
    utilisateur) et retourne les chunks les plus proches par similarité
    vectorielle
  - [ ] Le retrieval est cantonné aux documents appartenant à
    l'utilisateur authentifié
  - [ ] Tests vérifiant la pertinence sur un jeu de données synthétique
    (la bonne clause remonte en premier)

## story-08 — API chat RAG conversationnel
- État : todo
- Dépend de : story-07
- Description : En tant qu'utilisateur, je veux poser des questions en
  langage naturel sur mes documents et recevoir une réponse sourcée, afin
  de ne pas avoir à relire le contrat manuellement.
- Critères d'acceptation :
  - [ ] Endpoint de chat (streaming SSE) qui accepte une question + le ou
    les documents ciblés et retourne une réponse progressive
  - [ ] La réponse cite les passages/documents sources utilisés
  - [ ] Historique de conversation persisté par session/utilisateur
  - [ ] Entrées utilisateur sanitisées avant injection dans le prompt
    (atténuation de l'injection de prompt)
  - [ ] Tests sur les cas : réponse trouvée, aucune information
    pertinente (réponse honnête plutôt qu'inventée), requête vide ou
    malformée

## story-09 — UI chat conversationnel
- État : todo
- Dépend de : story-08
- Description : En tant qu'utilisateur, je veux une interface de chat
  pour dialoguer avec mes documents, afin d'obtenir des réponses
  rapidement.
- Critères d'acceptation :
  - [ ] Interface de chat avec affichage progressif de la réponse
    (streaming)
  - [ ] Affichage des sources citées
  - [ ] Sélecteur du ou des documents sur lesquels interroger
  - [ ] Gestion visible des erreurs (service indisponible, pas de
    réponse)
  - [ ] Tests des composants de chat

## story-10 — Résumé automatique de document
- État : todo
- Dépend de : story-07
- Description : En tant qu'utilisateur, je veux obtenir un résumé
  automatique de mon document indexé, afin d'en saisir l'essentiel sans
  le lire intégralement.
- Critères d'acceptation :
  - [ ] Génération d'un résumé du document via LLM à partir du contenu
    indexé
  - [ ] Résumé persisté et associé au document, accessible via l'API
  - [ ] Déclenchement automatique après indexation réussie (story-06) ou
    à la demande
  - [ ] Échec de l'appel LLM (timeout, erreur) géré sans crash, document
    marqué en échec d'analyse plutôt que bloqué indéfiniment
  - [ ] Tests sur un document synthétique vérifiant qu'un résumé non vide
    est produit, et couvrant le cas d'échec LLM

## story-11 — Extraction des clauses clés
- État : todo
- Dépend de : story-10
- Description : En tant qu'utilisateur, je veux que les clauses clés
  d'un document soient automatiquement extraites, afin de les retrouver
  sans recherche manuelle.
- Critères d'acceptation :
  - [ ] Extraction structurée (type de clause, texte, référence/position
    dans le document) pour au moins : résiliation, renouvellement,
    pénalités, exclusivité — **liste initiale à confirmer/étendre lors du
    `/fd-research` de cette story** (cf. zone floue PRD)
  - [ ] Clause non trouvée explicitement marquée comme « absente »
    plutôt qu'inventée
  - [ ] Résultat persisté et associé au document, accessible via l'API
  - [ ] Tests sur des contrats synthétiques couvrant la présence et
    l'absence de chaque type de clause

## story-12 — Score de risque
- État : todo
- Dépend de : story-11
- Description : En tant qu'utilisateur, je veux qu'un score de risque
  soit calculé à partir des clauses extraites d'un document, afin de
  prioriser les documents nécessitant mon attention.
- Critères d'acceptation :
  - [ ] Calcul d'un score de risque à partir des clauses extraites
    (story-11), avec une méthode documentée (règles et/ou LLM)
  - [ ] Le score est explicable : les clauses ayant contribué au score
    sont citées
  - [ ] Résultat persisté et associé au document, accessible via l'API
  - [ ] Tests sur un cas « à risque » (score élevé) et un cas
    « standard » (score faible), avec assertion sur la justification

## story-13 — UI dashboard
- État : todo
- Dépend de : story-10, story-11, story-12
- Description : En tant qu'utilisateur, je veux un tableau de bord
  listant mes documents avec leur score de risque et les alertes
  associées, afin de prioriser ce qui nécessite mon attention.
- Critères d'acceptation :
  - [ ] Liste des documents avec statut d'analyse, score de risque, et
    badge d'alerte si clause à risque détectée
  - [ ] Tri/filtre par score de risque ou statut
  - [ ] Accès au détail de l'analyse (résumé, clauses extraites) depuis
    le dashboard
  - [ ] Tests des composants dashboard

## story-14 — Durcissement sécurité transverse
- État : todo
- Dépend de : story-03, story-05, story-09, story-13
- Description : En tant que porteur du projet, je veux que l'application
  applique une base de sécurité transverse sur toutes les surfaces
  exposées, afin de limiter les risques d'abus et de fuite de données.
- Critères d'acceptation :
  - [ ] Rate limiting sur les endpoints sensibles (ex. par défaut
    proposé : 10 req/min/utilisateur sur `/api/auth/*`, 20 req/min sur
    `/api/chat` et `/api/documents`)
  - [ ] CORS configuré strictement (origines autorisées explicites)
  - [ ] Logs applicatifs sans donnée sensible (mot de passe, contenu de
    document, token)
  - [ ] Revue documentée des risques d'injection de prompt et des
    mesures en place
  - [ ] Dépendances scannées sans vulnérabilité critique connue
    (`pip-audit` / `npm audit` en CI)
  - [ ] Preuve (test ou vérification manuelle documentée) du rate
    limiting et du CORS

## story-15 — Déploiement démo publique
- État : todo
- Dépend de : story-14
- Description : En tant que porteur du projet, je veux déployer
  ContractIQ sur un environnement public, afin de pouvoir le démontrer.
- Critères d'acceptation :
  - [ ] Environnement de déploiement choisi et documenté (**bloqué tant
    que la zone floue correspondante du PRD n'est pas tranchée**)
  - [ ] Déploiement reproductible avec secrets/variables d'environnement
    gérés hors dépôt
  - [ ] Accès HTTPS fonctionnel
  - [ ] Smoke test post-déploiement (health check + scénario bout-en-bout
    minimal) documenté et exécuté
