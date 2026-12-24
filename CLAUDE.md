# CLAUDE.md

Consignes pour Claude Code dans ce dépôt. Le README présente le projet à un lecteur ; ce fichier dit comment y travailler.

## Le projet

Vérificateur de planning de gardes : on lui donne le planning d'un service de soins, il renvoie les règles enfreintes (repos quotidien, nuits consécutives, heures hebdomadaires, jours de repos demandés). Il ne construit aucun planning et ne doit jamais être présenté comme un solveur.

C'est un projet d'apprentissage. Steve vient de PHP / Symfony et d'Angular ; il apprend ici Python, Django, React et TypeScript, avec des tests et une CI. Dépôt public sur GitLab (`steveboulay/planning-gardes`), copié sur GitHub par un miroir qui ne reprend que `main`.

## Façon de travailler

- **Steve écrit le code de production.** Depuis le 3 décembre 2026, Claude peut fournir les tests complets d'un cycle ; pour le code, il donne les pistes et les notions utiles, sans l'écrire à la place de Steve, sauf demande explicite sur un point précis. Claude découpe le travail, explique, relit comme en revue de code, et vérifie chaque cycle sur sa propre implémentation avant de le donner. Steve doit pouvoir expliquer chaque ligne du dépôt, tests compris.
- **Test d'abord, un test à la fois.** Le test rouge est commité et poussé seul, puis le code qui le fait passer, dans un commit à part. Un pipeline rouge par commit de test est normal.
- **Un test vert dès son premier lancement ne prouve rien.** On le vérifie en réintroduisant à la main l'erreur qu'il vise, on le voit échouer, puis on remet le code en état.
- **Chaque condition du code a un test qui échoue sans elle.** Un test de rejet n'enfreint qu'une seule règle à la fois, sinon un autre contrôle le fait passer à tort.
- **Désigner les tests par leur nom**, jamais par un numéro : `test_rest_below_minimum_has_daily_rest_violation` côté back, `describe › it` côté front (`App › loads the next week`).
- **Expliquer par l'équivalent connu** quand il existe : Doctrine, API Platform, PHPUnit, Symfony Validator, `MockHttpClient`, `HttpClient` et `TestBed` d'Angular…
- **Vérifier avant d'affirmer.** Les versions sont récentes (Django 6.1, DRF 3.18, TypeScript 7, Vite 8, Vitest 5, SDK anthropic 2.16) et les habitudes prises sur d'anciennes versions trompent. Lire la documentation ou lancer le code avant d'affirmer un comportement.
- **Ne pas commiter ni pousser.** Steve le fait lui-même. Proposer un message de commit si on le demande.

## Organisation du dépôt

```
backend/
  planning_rules/   moteur de règles, en Python pur
  explanations/     explication d'une infraction par l'API Anthropic
  schedules/        modèles Django, migrations, admin, fixture demo.json
  api/              serializers et vues Django REST Framework
  config/           réglages et routes de Django
  tests/            tous les tests pytest ; conftest.py pour les fixtures partagées
frontend/src/       week.ts, api.ts, WeekGrid, ViolationList, App, et leurs tests
docs/               capture d'écran du README
compose.yaml        PostgreSQL 18 pour le développement
.gitlab-ci.yml      deux jobs : backend et frontend
NOTES-IA.md         journal de l'usage de l'IA, étape par étape
```

- `planning_rules` et `explanations` n'importent rien de Django. Le moteur doit pouvoir être testé seul.
- Les modèles Django se convertissent en objets du moteur par `to_engine()` ; le moteur ne reçoit jamais de modèle Django.
- Les vues restent minces : elles valident, appellent le moteur et renvoient la réponse. La règle « un poste finit après son début » est écrite dans `Shift` du moteur ; le serializer convertit sa `ValueError`.

## Commandes

Backend, depuis `backend/`. PostgreSQL doit tourner : `docker compose up -d` à la racine. Si pytest échoue avec `Connection refused` sur le port 5432, c'est que le conteneur n'est pas démarré.

```bash
uv sync
uv run pytest                                   # -vv pour les messages d'échec complets
uv run ruff check .
uv run ruff format .                            # --check dans la CI
uv run mypy .                                   # strict sur l'application, souple sur les tests
uv run python manage.py check
uv run python manage.py makemigrations --check --dry-run
uv run python manage.py runserver               # sans clé : le message du moteur remplace l'IA
uv run --env-file .env python manage.py runserver   # avec la clé de backend/.env
```

Front, depuis `frontend/`, avec Node 24 (voir `.nvmrc`) :

```bash
npm ci
npm run check        # oxlint, Prettier, Vitest, puis build (tsc -b) : le job de CI
npm run test:watch
npm run format
npm run dev          # port 5173 ; /api est relayé vers Django sur le port 8000
```

Démonstration : `uv run python manage.py migrate`, `uv run python manage.py loaddata demo`, Django et Vite lancés, puis http://localhost:5173/?date=2026-11-02 (une infraction de chaque catégorie).

Un travail n'est terminé que lorsque les contrôles de la CI passent en local pour la partie touchée.

## Conventions

- Code, identifiants et noms de tests en anglais. Docstrings, commentaires, messages d'erreur, README, journal et messages de commit en français.
- 100 caractères par ligne au plus, en Python comme en TypeScript. Ni ruff ni Prettier ne coupent les commentaires, et Prettier dépasse parfois la limite dans du texte JSX : recouper à la main.
- Guillemets doubles des deux côtés.
- Un commentaire dit pourquoi, pas ce que fait la ligne.
- Messages de commit sous la forme `Préfixe : phrase courte`, un commit par intention. Préfixes en usage : `Tests`, `Moteur`, `API`, `Explications`, `Persistance`, `Front`, `Socle`, `Docs`, `Journal IA`, `VS Code`.

## Pièges connus

### Backend

- **Migrations.** Tout changement de modèle se termine par `makemigrations` puis `migrate`, et la migration part dans le même commit que le code qui l'a fait naître. Sinon la CI échoue sur `makemigrations --check`. ruff ignore les migrations (`extend-exclude`).
- **Fichiers générés par Django** (`startapp`, `startproject`) : apostrophes simples et imports inutilisés. Lancer `uv run ruff format .` et nettoyer avant de commiter. Si `black` est installé sur le poste, Django le lance sur le dossier cible : vérifier `git status`.
- **Contraintes en base.** La base de test est construite à partir des migrations : pour vérifier un test de contrainte par mutation, modifier la migration et non le modèle, puis la remettre en état. La contrainte d'exclusion des chevauchements repose sur `TSTZRANGE` (les colonnes sont en `timestamp with time zone`), des bornes `[)`, l'extension `btree_gist` et une `condition` sans laquelle `full_clean()` lève une `DataError`.
- **Dates sans fuseau.** `USE_TZ = False` : le moteur ne manipule que des `datetime` naïfs, et l'API refuse une heure suivie d'un décalage ou de `Z`. Ne pas changer ce choix sans en discuter.
- **Requêtes.** `starting_between()` et `between()` font un `select_related("staff")` contre le N+1 ; `test_violations_are_computed_with_two_queries` le protège.
- **Tris.** Pour vérifier un test de tri par mutation, inverser le tri plutôt que le retirer : PostgreSQL peut rendre les lignes dans le bon ordre par hasard.
- **Typage.** mypy en mode strict (`[tool.mypy]` de `pyproject.toml`), avec les plugins de django-stubs et de djangorestframework-stubs. Dans `tests/`, le corps des fonctions est vérifié sans annotations obligatoires (`overrides` sur `tests.*`, qui demande `explicit_package_bases` faute de `__init__.py`). Les classes génériques prennent leur type entre crochets : `QuerySet["Modèle"]` (seul le nom du modèle entre guillemets), `ModelAdmin[Modèle]`, `ModelSerializer[Modèle]`, `ListAPIView[Modèle]`, et `Serializer[Any]` quand le serializer ne transforme pas un objet unique : les stubs de DRF ne savent pas typer `many=True` avec une liste. `ModelAdmin[...]` ne fonctionne à l'exécution que grâce à `django_stubs_ext.monkeypatch()`, en tête de `settings.py` : ne pas le retirer. Le plugin Django de mypy démarre Django : une erreur à l'import d'un modèle ou de l'admin fait planter mypy (INTERNAL ERROR) ; lire la trace avec `--show-traceback`.

### Explication par l'IA

Module `explanations`, endpoint `POST /api/schedule/violations/explain/`.

- **Le moteur décide, le modèle explique.** Le modèle n'est appelé que pour une infraction trouvée par le moteur dans le planning enregistré, et le message du moteur reste la référence : il est renvoyé dès que l'appel échoue ou que la réponse est écartée.
- **Ne jamais définir `ANTHROPIC_API_KEY` dans le terminal de la WSL.** Claude Code donnerait la priorité à cette variable sur l'abonnement. La clé du projet s'appelle `PLANNING_ANTHROPIC_API_KEY` et se trouve dans `backend/.env`, ignoré par Git. Ne jamais lire, afficher, copier ni commiter ce fichier.
- **Aucun test n'appelle la vraie API.** La fixture automatique `no_anthropic_api_key` vide la clé pour tous les tests, la fixture automatique `no_real_anthropic_client` fait échouer tout test qui créerait le vrai client, et la fixture `fake_anthropic` simule le transport HTTP du vrai client avec `httpx2.MockTransport`. N'en retirer aucune ; tout nouveau test passe par `fake_anthropic`. Pas de clé dans la CI.
- **Aucune donnée qui identifie un soignant** (code ou nom) ne part dans le prompt. `test_staff_member_is_not_identified_to_the_ai` le vérifie.
- **Requête :** réflexion coupée (`thinking` à `disabled`), sortie JSON imposée par `output_config`, pas de `temperature`, `top_p` ni `top_k`. Toute réponse passe par `validated_explanation`, qui vérifie dans l'ordre la raison d'arrêt, le bloc de texte unique, le JSON, la règle, l'explication non vide et sa longueur.

### Front

- **Dates.** Ne jamais lire un jour avec `new Date("2026-11-02")`, qui donne minuit UTC : construire avec `new Date(année, mois - 1, jour)`, ajouter des jours avec `setDate`, jamais en millisecondes. Les heures renvoyées par l'API, sans fuseau, se lisent comme des chaînes. Garder `TZ: "Europe/Paris"` dans la configuration de Vitest : sans lui, la CI, qui tourne en UTC, ne voit pas les erreurs au changement d'heure.
- **`fetch`** ne lève rien sur un 404 ou un 500 : `response.ok` est vérifié dans `api.ts`.
- **Lint : oxlint, pas ESLint.** typescript-eslint ne gère pas encore TypeScript 7. Ne pas ajouter ESLint.
- **Tests de composants.** Chercher les éléments par rôle et par texte (`getByRole`, `findBy…`), jamais par classe CSS. `getByText` ne lit que le texte propre d'un élément : pour une ligne qui contient d'autres éléments, utiliser `toHaveTextContent`. Préférer une vérification de présence à une vérification d'absence, qui passe aussi quand on cherche mal.
- **Mise en page.** jsdom ne calcule aucun rendu : la mise en page se vérifie dans un navigateur.

## Git et GitLab

- Une branche par étape (`feat/…`) ou par correction (`docs/…`), une merge request sur GitLab, fusion sans squash.
- Ne jamais pousser sur le dépôt GitHub : c'est le miroir de `main`.
- L'identité de commit (adresse noreply GitLab) est configurée pour ce dépôt seulement : ne pas la modifier.
- Avant un commit, `git status` et `git diff --stat` : un fichier oublié ou des suppressions inattendues s'y voient.
- Réécrire l'historique seulement sur une branche de travail, et pousser avec `--force-with-lease`, jamais `--force`. Pour corriger un commit ancien : `git commit --fixup <commit>`, puis `git rebase --autosquash`.
- Fusion avec glab : `glab mr merge <n> --sha <commit relu> --remove-source-branch --message "$(cat fichier)"`. Écrire le message dans un fichier avec un here-document délimité par `'EOF'` : entre guillemets doubles, bash remplace `!6` par une commande de l'historique.

## Postes de travail

Steve travaille sur deux postes sous WSL, le Bureau et le Portable, avec le dépôt dans `~/projects/planning-gardes` sur chacun. Commencer par `git pull --ff-only`. Les versions des outils peuvent différer d'un poste à l'autre : en cas d'erreur d'installation, comparer `node --version` et `uv --version` avec `.nvmrc` et la CI.

## Journal de l'IA

`NOTES-IA.md` note, étape par étape, ce que l'IA a proposé, ce que Steve a gardé ou corrigé, et comment il l'a vérifié. Il est écrit à la première personne, au nom de Steve, et le travail fait avec Claude Code y entre comme le reste. Claude peut proposer une entrée ; Steve la relit avant de l'intégrer. Les erreurs de l'IA y figurent aussi, sans enjoliver.

Format d'une étape :

```markdown
## AAAA-MM-JJ · Étape N : titre

- **Demandé à l'IA :** …
- **Proposé :** …
- **Gardé / corrigé :** …
- **Vérifié par :** …
- **Bilan :** … (ce qui a bien marché, ce qui a moins bien marché)
- **Appris :** …

### Tests

- `nom_du_test` : comment il est né, et comment il a été vérifié.
```

Depuis l'étape 4 ter, l'IA a deux rôles à ne pas mélanger dans le journal : outil de développement, et brique du produit.

## Feuille de route

0 socle · 1 moteur de règles · 2 API · 3 persistance PostgreSQL · 4 front · 4 bis messages sans le soignant · 4 ter explication par l'IA · v0.1.0 · v0.1.1.

Étapes 0 à 4 ter fusionnées. Version 0.1.0 publiée le 4 décembre 2026 (tag `v0.1.0`, sur la fusion de l'étape 4 ter, avec Django 6.1.3), puis version corrective 0.1.1 le même jour (tag `v0.1.1` : Django 6.1.4 et dépendances à jour). Un tag publié ne se déplace pas : une erreur de tag se corrige par une nouvelle version. Le développement s'arrête à la version 0.1.1. Les scénarios Playwright, la Popover API, la mesure de la justesse des explications, Redux Toolkit et mypy restent des pistes, listées dans « Pistes » du README : ne pas les commencer sans que Steve le demande.

Les limites listées dans « Choix et limites » du README sont des choix documentés : ne pas les « corriger » sans en parler.
