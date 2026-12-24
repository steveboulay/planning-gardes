# Planning de gardes : vérificateur de règles

[![pipeline](https://gitlab.com/steveboulay/planning-gardes/badges/main/pipeline.svg)](https://gitlab.com/steveboulay/planning-gardes/-/pipelines) [![quality gate](https://sonarcloud.io/api/project_badges/measure?project=steveboulay_planning-gardes&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=steveboulay_planning-gardes)

Version 0.1.1, décembre 2026 : voir les [releases](https://gitlab.com/steveboulay/planning-gardes/-/releases).

On lui donne le planning d'un service de soins, il renvoie les règles enfreintes : repos insuffisant, trop de nuits d'affilée, trop d'heures dans la semaine, jour de repos demandé non respecté. Il ne construit pas de planning, il contrôle celui qu'on lui soumet. Sur demande, il fait expliquer une infraction en français par un modèle d'Anthropic, sans jamais lui laisser décider s'il y a infraction.

Projet personnel, écrit pour apprendre Python, puis Django et React, en venant de PHP et Symfony. Le code suit la méthode « test d'abord », avec pytest pour le backend et Vitest pour le front (les écarts sont notés dans le journal), et la CI GitLab le vérifie à chaque push.

## Les règles

Le moteur est en Python pur, sans dépendance à Django, dans `backend/planning_rules/`. Chaque règle est une fonction qui reçoit des postes et renvoie une liste d'infractions. Les seuils sont des paramètres.

| Fonction | Code | Catégorie | Règle |
|---|---|---|---|
| `check_daily_rest(shifts, min_rest)` | `repos_quotidien` | légale | Entre deux postes d'un même soignant, le repos dure au moins `min_rest`. Infraction datée du jour du second poste. |
| `check_consecutive_nights(shifts, max_nights)` | `nuits_consecutives` | collective | Pas plus de `max_nights` nuits sur des jours qui se suivent. Une infraction pour chaque nuit au-delà de la limite. |
| `check_weekly_hours(shifts, max_duration)` | `heures_hebdomadaires` | légale | Pas plus de `max_duration` par semaine, du lundi au dimanche. Un poste compte dans la semaine où il commence. Infraction datée du lundi. |
| `check_day_off_requests(shifts, requests)` | `desiderata` | individuelle | Une infraction pour chaque demande de repos qui tombe un jour où le soignant a un poste qui commence. |

`check_schedule(shifts, requests, config)` lance les quatre règles et renvoie toutes les infractions, triées par jour, puis par soignant, puis par code de règle.

Les seuils par défaut sont regroupés dans `DEFAULT_CONFIG` (`RulesConfig`) :

- **repos quotidien : 12 heures**, le minimum de la fonction publique hospitalière (décret n° 2002-9 du 4 janvier 2002). Il peut être abaissé à 11 heures : c'est le minimum des salariés de droit privé (Code du travail, article L3131-1), et celui que la fonction publique hospitalière autorise après un accord avec les organisations syndicales (décret n° 2021-1544 du 30 novembre 2021) ;
- **nuits consécutives : 3**, une règle de service et non une règle légale ;
- **durée hebdomadaire : 48 heures** (directive européenne 2003/88/CE).

## Exemple

Depuis le dossier `backend/`, avec `uv run python` :

```python
from datetime import datetime

from planning_rules.models import Shift, ShiftKind
from planning_rules.rules import check_schedule

shifts = [
    Shift(
        staff_id="nurse-1",
        start=datetime(2026, 11, 2, 8, 0),
        end=datetime(2026, 11, 2, 20, 0),
        kind=ShiftKind.DAY,
    ),
    Shift(
        staff_id="nurse-1",
        start=datetime(2026, 11, 3, 7, 0),
        end=datetime(2026, 11, 3, 19, 0),
        kind=ShiftKind.DAY,
    ),
]

for violation in check_schedule(shifts):
    print(violation.day, violation.staff_id, violation.category.value, violation.message)
```

```
2026-11-03 nurse-1 légale Repos de 11:00 inférieur à 12:00.
```

## Base de données

Les soignants, les postes et les demandes de repos sont stockés dans PostgreSQL 18, lancé avec Docker Compose. Depuis la racine du dépôt :

```bash
docker compose up -d
cd backend
uv run python manage.py migrate
uv run python manage.py loaddata demo
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

`loaddata demo` charge une semaine de démonstration, du 2 au 8 novembre 2026, avec une infraction de chaque catégorie. L'admin de Django, à l'adresse http://127.0.0.1:8000/admin/, permet de consulter et de saisir les données.

La base refuse trois sortes de données incohérentes, par des contraintes PostgreSQL : un poste qui finit avant de commencer, une demande de repos enregistrée deux fois, et deux postes d'un même soignant qui se chevauchent. Cette dernière est une contrainte d'exclusion, propre à PostgreSQL, qui s'appuie sur l'extension `btree_gist`.

## L'API

Une API Django REST Framework expose le moteur de trois façons : un endpoint sans état, qui vérifie le planning envoyé en JSON, des endpoints de lecture, qui vérifient le planning enregistré en base, et un endpoint qui fait expliquer une infraction enregistrée par l'IA. Le code est réparti en cinq dossiers de `backend/` : `planning_rules/` pour le moteur, `explanations/` pour l'appel à l'API d'Anthropic, `schedules/` pour les modèles et l'admin, `api/` pour les serializers et les vues, `config/` pour les réglages de Django.

### Vérifier un planning envoyé

```bash
curl -X POST http://127.0.0.1:8000/api/schedule/check/ \
  -H "Content-Type: application/json" \
  -d '{
    "shifts": [
      {"staff_id": "nurse-1", "start": "2026-11-02T08:00:00", "end": "2026-11-02T20:00:00", "kind": "jour"},
      {"staff_id": "nurse-1", "start": "2026-11-03T07:00:00", "end": "2026-11-03T19:00:00", "kind": "jour"}
    ],
    "day_off_requests": [{"staff_id": "nurse-1", "day": "2026-11-03"}],
    "config": {"min_daily_rest": "12:00:00"}
  }'
```

```json
{
  "violations": [
    {
      "rule": "desiderata",
      "category": "individuelle",
      "staff_id": "nurse-1",
      "day": "2026-11-03",
      "message": "Poste un jour de repos demandé."
    },
    {
      "rule": "repos_quotidien",
      "category": "légale",
      "staff_id": "nurse-1",
      "day": "2026-11-03",
      "message": "Repos de 11:00 inférieur à 12:00."
    }
  ]
}
```

Chaque infraction donne sa règle, sa catégorie, le soignant concerné (`staff_id`), son jour et un message. Le message décrit seulement l'infraction : il ne répète ni le soignant ni le jour, que chaque client présente à sa façon.

Format de la requête :

- `shifts` est obligatoire, éventuellement vide ; `day_off_requests` et `config` sont facultatifs.
- Les dates et heures sont au format `AAAA-MM-JJTHH:MM:SS`, sans fuseau horaire (`2026-11-02T08:00:00`) : une heure suivie d'un décalage (`+01:00`) ou de `Z` est refusée, comme une heure sans secondes. Les jours sont au format `2026-11-03`.
- `kind` vaut `"jour"` ou `"nuit"`.
- Dans `config`, `min_daily_rest` et `max_weekly_duration` sont des durées positives ou nulles au format `HH:MM:SS` (`"48:00:00"` est accepté), et `max_consecutive_nights` un entier au moins égal à 1. Un seuil absent garde sa valeur par défaut.

Erreurs : un code 400 avec le détail des champs en faute, par exemple `{"shifts": {"0": {"non_field_errors": ["Un poste doit se terminer après son début."]}}}` pour un poste qui finit avant de commencer, et un code 405 pour toute autre méthode que POST.

### Lire le planning enregistré

- `GET /api/staff/` : les soignants, triés par code.
- `GET /api/shifts/?start=2026-11-02&end=2026-11-08` : les postes qui commencent dans la période, bornes incluses, triés par début.
- `GET /api/schedule/violations/?start=2026-11-02&end=2026-11-08` : les infractions du planning enregistré pour la période, avec les seuils par défaut.

`start` et `end` sont obligatoires. Une période d'un seul jour est acceptée, une période qui finit avant de commencer est refusée (code 400).

Avec les données de démonstration :

```bash
curl "http://127.0.0.1:8000/api/schedule/violations/?start=2026-11-02&end=2026-11-08"
```

```json
{
  "violations": [
    {
      "rule": "repos_quotidien",
      "category": "légale",
      "staff_id": "nurse-1",
      "day": "2026-11-03",
      "message": "Repos de 11:00 inférieur à 12:00."
    },
    {
      "rule": "nuits_consecutives",
      "category": "collective",
      "staff_id": "nurse-2",
      "day": "2026-11-05",
      "message": "Plus de 3 nuits consécutives."
    },
    {
      "rule": "desiderata",
      "category": "individuelle",
      "staff_id": "nurse-3",
      "day": "2026-11-06",
      "message": "Poste un jour de repos demandé."
    }
  ]
}
```

### Faire expliquer une infraction

`POST /api/schedule/violations/explain/` demande l'explication d'une infraction du planning enregistré (voir « Explication par l'IA »). Le corps reprend l'infraction telle que la renvoie `GET /api/schedule/violations/`, avec la période où elle a été trouvée :

```bash
curl -X POST http://127.0.0.1:8000/api/schedule/violations/explain/ \
  -H "Content-Type: application/json" \
  -d '{"start": "2026-11-02", "end": "2026-11-08", "staff_id": "nurse-1", "day": "2026-11-03", "rule": "repos_quotidien", "message": "Repos de 11:00 inférieur à 12:00."}'
```

Avec une clé et les données de démonstration :

```json
{
  "explanation": "Entre la fin de la garde de jour du 2 novembre 2026 à 20:00 et le début de celle du 3 novembre à 07:00, le repos n'est que de 11 heures, alors que le seuil minimal de repos quotidien est fixé à 12 heures. Il manque donc une heure de repos pour respecter la règle.",
  "source": "ia"
}
```

Sans clé :

```json
{
  "explanation": "Repos de 11:00 inférieur à 12:00.",
  "source": "moteur",
  "reason": "non_configuree"
}
```

- `source` vaut `"ia"` quand l'explication vient du modèle. Sinon, il vaut `"moteur"`, `explanation` reprend le message du moteur, et `reason` dit pourquoi : `"non_configuree"` quand le serveur n'a pas de clé, `"ia_indisponible"` quand l'appel a échoué ou que la réponse du modèle a été écartée. Dans ce second cas, une nouvelle demande peut aboutir.
- Le serveur recalcule les infractions de la période et cherche celle qui a le même soignant, le même jour, la même règle et le même message. Il n'explique que ce que le moteur a trouvé. Le message distingue deux repos trop courts le même jour ; le modèle ne reçoit pas le texte de la requête, mais l'infraction recalculée.
- Erreurs : 400 pour un champ manquant ou une période inversée, 404 quand aucune infraction ne correspond, 405 pour toute autre méthode que POST. POST plutôt que GET : chaque appel coûte, et une requête GET peut être rejouée sans clic, par un préchargement ou un robot.

## Le front

![La semaine du 2 novembre 2026 avec les données de démonstration](docs/front-semaine.png)

Une page React et TypeScript, dans `frontend/`, affiche une semaine : une ligne par soignant, une colonne par jour, et chaque poste dans la cellule du jour où il commence. Une cellule en infraction est encadrée de rouge, et un clic sur « 1 infraction » déplie les messages. La liste de toutes les infractions de la semaine suit la grille, avec le nom du soignant et le jour de chacune. Deux boutons passent à la semaine précédente ou suivante. Le bouton « Expliquer » de chaque ligne de la liste fait expliquer l'infraction par l'IA (voir « Explication par l'IA »).

Django doit tourner sur le port 8000 (voir « Base de données »). Dans un second terminal :

```bash
cd frontend
npm ci
npm run dev
```

La page est à l'adresse http://localhost:5173/?date=2026-11-02. Le paramètre `date` choisit la semaine affichée ; sans lui, c'est la semaine du jour. En développement, Vite transmet les appels à `/api` au serveur Django.

Le code est réparti en cinq fichiers de `frontend/src/` :

- `week.ts` : le calcul des dates, sans React (lundi de la semaine, sept jours, ajout de semaines, mise en forme) ;
- `api.ts` : les types des réponses de l'API, le chargement d'une semaine par trois appels lancés ensemble, et la demande d'explication d'une infraction ;
- `WeekGrid.tsx` : la grille ;
- `ViolationList.tsx` : la liste des infractions, avec le bouton « Expliquer » et l'explication de chaque ligne ;
- `App.tsx` : la page, avec la navigation, le chargement et l'affichage d'une erreur.

Les tests, écrits avec Vitest et Testing Library, cherchent les éléments comme le ferait un lecteur d'écran : par leur rôle et leur texte. Les appels à l'API y sont simulés en remplaçant `fetch`.

## Explication par l'IA

Le serveur demande à Claude Haiku 5.5, un modèle d'Anthropic, d'expliquer en français pourquoi le planning enfreint la règle. La page affiche sa réponse sous le message du moteur, suivie de la mention « Explication générée par IA, à vérifier. ».

Le principe : le moteur décide, le modèle explique. Le modèle ne dit jamais s'il y a infraction. Il n'explique qu'une infraction trouvée par le moteur dans le planning enregistré, et le message du moteur reste affiché dans tous les cas.

### Activer l'explication

Sans clé, tout fonctionne : le bouton répond « L'explication par l'IA n'est pas activée sur ce serveur. ». Pour l'activer, il faut une clé de l'API Anthropic, créée dans la [Console](https://platform.claude.com), écrite dans un fichier `backend/.env`, ignoré par Git :

```
PLANNING_ANTHROPIC_API_KEY=sk-ant-...
```

Puis Django se lance en lisant ce fichier :

```bash
cd backend
uv run --env-file .env python manage.py runserver
```

La variable porte un nom propre au projet. `ANTHROPIC_API_KEY`, définie dans le terminal, serait aussi lue par Claude Code, qui ferait alors passer sa propre consommation sur le compte API.

Réglages, dans `config/settings.py` :

- le modèle, `claude-haiku-5-5`, à changer avec la variable `PLANNING_ANTHROPIC_MODEL` ;
- 400 jetons au plus par réponse ;
- 15 secondes d'attente au plus par tentative, et une seule nouvelle tentative en cas d'erreur.

Une explication envoie environ 1 000 jetons et en reçoit 400 au plus : moins de 0,0003 $ au tarif de Haiku 5.5 en décembre 2026.

### Ce qui part chez Anthropic

L'infraction (règle, catégorie, jour et message), les trois seuils, et les postes et les demandes de repos du soignant concerné sur la période. Ni son code ni son nom : la page les affiche déjà, et le modèle n'en a pas besoin. Les postes des autres soignants ne partent pas.

### Ce qui est vérifié dans la réponse

La requête impose une réponse JSON à deux champs, `rule` et `explanation`, et coupe la réflexion du modèle, qui consommerait sinon une partie des 400 jetons. Le serveur écarte ensuite toute réponse :

- interrompue, par le plafond de jetons ou par un refus du modèle ;
- qui ne contient pas exactement un bloc de texte ;
- qui n'est pas un objet JSON avec une explication en texte ;
- qui porte sur une autre règle que celle demandée ;
- dont l'explication est vide, ou dépasse 600 caractères.

Une réponse écartée, comme une erreur de l'API, laisse un avertissement dans le journal de Django, et la page affiche « L'IA n'a pas donné d'explication. ».

### Dans la page

- Pendant l'appel, la ligne affiche « Explication en cours… ».
- Quand l'IA n'a rien donné, ou que la requête a échoué (réseau, serveur arrêté), le bouton devient « Réessayer ».
- Le bouton reste en place et devient inactif pendant l'appel et une fois l'explication reçue. Il porte `aria-disabled` et non `disabled` : un bouton `disabled` perd le focus, qui repartirait au début de la page pour un utilisateur au clavier.
- L'état de la demande s'affiche dans une zone `role="status"`, présente dès l'affichage de la ligne, que les lecteurs d'écran annoncent à chaque changement.

## Lancer les tests

### Backend

Il faut [uv](https://docs.astral.sh/uv/), qui installe Python 3.13 si besoin.

```bash
docker compose up -d
cd backend
uv sync
uv run pytest --cov
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run python manage.py check
uv run python manage.py makemigrations --check --dry-run
```

L'option `--cov` affiche aussi la couverture des tests.

mypy vérifie les types en mode strict sur le code de l'application. Dans les tests, il vérifie le corps des fonctions sans exiger d'annotations.

Les tests n'appellent jamais l'API d'Anthropic et n'ont besoin d'aucune clé. Une fixture vide la clé avant chaque test, une autre fait échouer tout test qui créerait le vrai client, et les tests de l'explication passent par une fausse API, branchée sur le transport HTTP du vrai client du SDK.

### Front

Il faut Node 24.15 ou plus récent (voir `frontend/.nvmrc`).

```bash
cd frontend
npm ci
npm run check
npm test -- --coverage
```

`npm run check` enchaîne oxlint, Prettier, les tests Vitest, puis le build, qui vérifie aussi les types.
`npm test -- --coverage` affiche la couverture des tests.

La CI GitLab lance les mêmes contrôles à chaque push, avec la couverture des tests, dans deux jobs : `backend` et `frontend`. Un troisième job, `sonarcloud`, envoie ensuite le code et les deux rapports de couverture à [SonarQube Cloud](https://sonarcloud.io/summary/new_code?id=steveboulay_planning-gardes). Il tourne sur chaque merge request et sur `main`, et échoue si le quality gate n'est pas vert.

## Choix et limites

- Les dates n'ont pas de fuseau horaire. Une nuit qui traverse un changement d'heure dure en réalité 11 ou 13 heures.
- La durée hebdomadaire est comptée par semaine civile, du lundi au dimanche, alors que la réglementation raisonne sur toute période de sept jours.
- Deux postes d'un même soignant qui se chevauchent sont refusés par la base. Envoyés à `POST /api/schedule/check/`, qui ne stocke rien, ils apparaissent toujours comme un repos négatif.
- Une demande de repos ne peut pas être enregistrée deux fois. Envoyée deux fois à `POST /api/schedule/check/`, elle donne toujours deux infractions.
- Une nuit qui commence la veille d'un jour de repos demandé et se termine ce jour-là n'est pas une infraction : la règle porte sur le jour où le poste commence.
- L'API n'a pas d'authentification : c'est une API de démonstration. Aucun endpoint n'écrit en base, les données se saisissent dans l'admin ou se chargent par fixture.
- Les infractions d'une période ne voient que les postes de cette période : un repos trop court entre le dimanche soir et le lundi matin de la semaine suivante, ou une série de nuits commencée la semaine précédente, n'est pas signalé.
- Les identifiants de `compose.yaml` sont des valeurs de développement pour une base locale, pas des secrets.
- Le front fait confiance à la forme des réponses de l'API : les types TypeScript décrivent le JSON attendu, mais rien ne le vérifie à l'exécution.
- Les messages d'une cellule se déplient avec un élément HTML `<details>`. Ils se referment par un second clic, mais pas par un clic ailleurs ni par la touche Échap. La Popover API du navigateur le permettrait, mais jsdom, dans lequel tournent les tests, ne la gère pas.
- La mise en page n'est couverte par aucun test, puisque jsdom ne calcule pas de rendu. Elle a été vérifiée à la main dans un navigateur.
- Une explication peut passer tous les contrôles et rester fausse. D'où la mention « à vérifier », et le message du moteur toujours affiché. La justesse des explications n'est pas mesurée.
- Ni cache ni limitation du débit : chaque demande est un appel payant. Le bouton devient inactif une fois l'explication reçue, mais un rechargement de la page permet de la redemander.
- Le modèle reçoit les seuils par défaut, comme le calcul des infractions enregistrées.
- Deux infractions identiques en tout point, deux repos de même durée le même jour, reçoivent la même explication : les données envoyées au modèle sont les mêmes.

## Usage de l'IA

L'IA a deux rôles dans ce projet.

- Pendant le développement, Claude (Anthropic) m'aide : découpage des étapes, explications, revue de code. Le journal [NOTES-IA.md](NOTES-IA.md) note, étape par étape, ce que l'IA a proposé, ce que j'ai gardé ou corrigé, et comment je l'ai vérifié.
- Dans le produit, Claude Haiku 5.5 explique les infractions (voir « Explication par l'IA »).

## Pistes

Le développement s'arrête à la version 0.1.1. Les pistes suivantes ne sont pas prévues ; elles disent ce qui viendrait ensuite :

- des scénarios de bout en bout avec Playwright, dans un vrai navigateur, qui couvriraient aussi la mise en page ;
- une fenêtre pour les messages d'une cellule avec la Popover API, testée par ces scénarios ;
- la justesse des explications de l'IA, mesurée sur un jeu d'infractions dont l'explication attendue est connue.

## Licence

MIT. Voir [LICENSE](LICENSE).
