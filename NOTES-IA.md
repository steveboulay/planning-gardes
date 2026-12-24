# Journal d'utilisation de l'IA

Ce projet est développé avec l'aide de Claude (Anthropic). J'écris le code et les tests ; l'IA prépare le socle, découpe les étapes et relit mes merge requests. Ce journal note, étape par étape, ce que l'IA a proposé, ce que j'ai gardé ou corrigé, et comment je l'ai vérifié.

## 2026-11-12 · Étape 0 : socle

- **Demandé à l'IA :** un socle Python avec uv, pytest et ruff, et une CI GitLab qui lance les mêmes contrôles qu'en local.
- **Proposé :** les commandes d'initialisation, la configuration de pytest et ruff dans `pyproject.toml`, un test minimal et le fichier `.gitlab-ci.yml`.
- **Gardé / corrigé :**
  - La commande `uv init --app` proposée créait un projet empaqueté (dossier `src/`) avec uv 0.13.7. Corrigée en `uv init --app --no-package`.
  - J'avais placé `.gitignore` et `.gitlab-ci.yml` dans `backend/` : aucun pipeline ne se lançait. Déplacés à la racine avec `git mv`.
  - Une règle de ma configuration Git globale ignorait `.vscode/` sur un seul de mes deux postes. Retirée.
- **Vérifié par :** `ruff check`, `ruff format --check` et `pytest` en local, puis le pipeline GitLab, vert après la vérification d'identité du compte.

## 2026-11-12 · Étape 1 : moteur de règles

- **Demandé à l'IA :** le découpage de l'étape en tests, un accompagnement pas à pas pour le premier, car je n'avais jamais écrit de Python, puis une revue de chaque test et de chaque règle, sans la solution : l'IA donnait les notions et les pistes, j'écrivais le code.
- **Proposé :**
  - le premier test et la classe `Shift`, expliqués ligne par ligne avec leurs équivalents PHP ;
  - pour la suite, des noms de tests, des pistes (tri, regroupement, ensembles, semaines ISO) et les cas limites à couvrir ;
  - pour chaque test vert dès le premier lancement, l'erreur à réintroduire pour vérifier qu'il sait échouer ;
  - le premier jet du README, rédigé à partir du code.
- **Gardé / corrigé :**
  - Plusieurs de mes choix ont remplacé les pistes de l'IA : un tri unique sur `attrgetter("staff_id", "start")` au lieu d'un regroupement, `isocalendar()` au lieu de `weekday()`, une infraction par demande de repos plutôt que par poste, un plafond hebdomadaire exprimé en `timedelta`.
  - L'IA s'est trompée au moins deux fois : elle a invoqué la règle B008 à tort pour un `timedelta`, et elle a compté une longueur de ligne en octets au lieu de caractères.
  - Deux règles ont été écrites avant leurs tests (nuits consécutives, heures hebdomadaires). La première a été rattrapée par des tests vérifiés un à un ; la seconde, mise de côté jusqu'à l'échec de son test.
  - La revue a trouvé plusieurs tests qui ne pouvaient pas échouer : données mal choisies, mauvais soignant, poste de jour à la place d'une nuit. Tous ont été corrigés.
  - Limite conservée : les postes qui se chevauchent. Deux approches ont été envisagées, refuser le planning ou créer une règle dédiée ; le choix est reporté.
- **Vérifié par :** ruff et pytest en local, le pipeline GitLab à chaque push, et, pour chaque test vert dès le premier lancement, la réintroduction volontaire de l'erreur qu'il vise. La CI a rattrapé deux oublis : une règle non commitée, et un résultat attendu manquant dans un test.
- **Bilan :** quatre règles, `check_schedule` et `RulesConfig`, couverts par 41 tests.
  - Ce qui a bien marché : écrire le test d'abord, quand je l'ai fait ; vérifier chaque test en réintroduisant une erreur, ce qui a démasqué plusieurs tests inutiles ; une revue qui donne des pistes sans la solution, ce qui m'a obligé à comprendre chaque ligne.
  - Ce qui a moins bien marché : écrire le code avant le test quand l'idée était déjà en tête ; le copier-coller d'un test à l'autre, à l'origine de la plupart des erreurs (mauvais soignant, mauvaise date, mauvais type de poste) ; un fichier oublié dans un commit.
- **Appris :**
  - Python ne vérifie pas les types annotés à l'exécution, contrairement à PHP.
  - `@dataclass` génère le constructeur à partir des champs.
  - L'indentation délimite les blocs.
  - `len()` est une fonction et pas une méthode.
  - `date` et `datetime` sont deux types distincts.
  - `git reset --soft` permet de refaire un commit.
  - Les dictionnaires (`dict`) sont l'équivalent des tableaux associatifs de PHP ; `collections.defaultdict` crée automatiquement une valeur vide pour une clé absente, et `.items()` parcourt à la fois les clés et les valeurs.
  - Python compare les tuples élément par élément, ce qui permet de trier sur plusieurs critères avec `operator.attrgetter`.
  - `continue` passe directement au tour de boucle suivant.
  - Une valeur par défaut immuable comme un `timedelta` ne pose pas de problème, contrairement à une liste.
  - Les compréhensions de liste et les expressions génératrices.
  - `+` met deux listes bout à bout.
  - Un test vert ne prouve rien tant qu'on ne l'a pas vu échouer : on le vérifie en réintroduisant l'erreur qu'il vise.
  - `isocalendar()` et l'année ISO : la semaine 53 de 2026 va du lundi 28 décembre 2026 au dimanche 3 janvier 2027.
  - `divmod()` découpe une durée en heures et en minutes.
  - L'ordre des arguments de `datetime` : année, mois, jour, heure, minute.
  - Ce qui n'est pas une règle va dans son propre module, et les imports partent de `backend/`, pas de la racine du dépôt.
  - Les ensembles (`set`), les compréhensions d'ensemble et l'opérateur `in`.
  - Les codes de `strftime` dans une f-string : `{jour:%d/%m/%Y}`.
  - Un commentaire explique pourquoi, pas ce que fait la ligne.
  - `git status` avant chaque push : un fichier modifié mais non commité ne part pas.
  - Une valeur par défaut n'est évaluée qu'une fois, à la définition de la fonction (règle B008) ; une constante de module rend ce partage explicite.
  - `collections.abc.Sequence` pour un paramètre qui accepte une liste ou un tuple.
  - Le tri de Python est stable : à égalité de clé, l'ordre de départ est conservé.
  - On ne remplit jamais les valeurs attendues d'un test en recopiant la sortie du code.
  - `git rm` supprime un fichier et prépare sa suppression dans le même geste.
  - Sans licence, un dépôt public peut être lu mais pas réutilisé : la licence MIT donne ce droit, sans garantie.

### Tests

- `test_shift_ending_before_its_start_is_rejected`, poste qui finit avant de commencer : écrit avec l'IA, ligne par ligne.
- `test_overnight_shift_duration_spans_midnight`, durée d'un poste de nuit à cheval sur minuit : écrit seul. Nom traduit par l'IA ; deux corrections pendant la revue, la comparaison avec `12` au lieu d'un `timedelta`, et l'import manquant de `timedelta`.
- `test_empty_schedule_has_no_daily_rest_violation`, planning vide sans infraction de repos : écrit à partir de squelettes à trous fournis par l'IA, pour le test comme pour la fonction. Nom proposé par l'IA. La revue a montré que `assert not violations` laissait passer une fonction qui renvoie `None` : remplacé par `assert violations == []`.
- `test_rest_equal_to_minimum_has_no_daily_rest_violation`, repos égal au minimum (12 heures pile) : écrit seul, nom corrigé pendant la revue. Passé du premier coup, puisque la règle renvoyait encore une liste vide. Vérifié après le test `test_rest_below_minimum_has_daily_rest_violation` : en remplaçant `<` par `<=` dans la règle, il échoue.
- `test_rest_below_minimum_has_daily_rest_violation`, repos de 11 heures : écrit seul, puis corrigé pendant la revue sur quatre points : un nom qui contredisait l'assertion, `violations != []` trop faible (vrai aussi pour `None`), `violations.__len__` sans parenthèses au lieu de `len(violations)`, et `datetime` au lieu de `date` pour le jour. Ce test a fait naître `Violation`, `RuleCategory` et la règle, écrite avec `itertools.pairwise`.
- `test_shifts_of_different_staff_have_no_daily_rest_violation`, postes de deux soignants différents : écrit seul. Il échouait bien avec la première version de la règle, qui comparait tous les postes qui se suivent dans la liste, quel que soit le soignant.
- `test_shifts_interleaved_with_another_staff_have_a_daily_rest_violation` (ajouté au plan), postes d'un soignant intercalés avec ceux d'un autre (A, B, A) : idée venue de la revue, test écrit seul. Une simple vérification du soignant dans la boucle l'aurait laissé échouer, car les deux postes de A ne se suivent pas dans la liste. Ce test m'a obligé à revoir la conception de la règle : l'IA m'a présenté deux approches, le regroupement par soignant ou le tri, et j'ai choisi et écrit le regroupement avec `collections.defaultdict`. La revue a fait retirer une condition sur le soignant devenue inutile.
- Remaniement, fonction `make_shift` pour créer les postes dans les tests : écrite seul. Durée de 12 heures par défaut, modifiable pour créer des postes atypiques (10 h 15, par exemple). Aucune assertion modifiée ; les tests passaient avant et après. L'IA a expliqué la virgule finale « magique » de ruff, qui garde un appel déplié sur plusieurs lignes : une fois retirée, chaque création de poste tient sur une ligne. L'IA avait d'abord conseillé une valeur par défaut `None` en invoquant la règle B008 ; c'était faux, un `timedelta` est immuable et peut servir directement de valeur par défaut. Corrigé ensuite.
- `test_unsorted_shifts_have_no_daily_rest_violation`, postes dans le désordre : test et correction écrits seul. Avant la correction, le test échouait sur un repos négatif de 36 heures, que Python affiche sous la forme `-2 days, 12:00:00`. J'ai remplacé le regroupement par `defaultdict` par un tri unique avec `sorted()` et `operator.attrgetter("staff_id", "start")` : les postes de chaque soignant se suivent alors dans l'ordre chronologique, et `continue` saute les paires de deux soignants différents. L'IA a vérifié l'échec du test avant la correction et contrôlé, en modifiant volontairement le code, que les tests existants protègent le tri et le saut entre soignants.
- `test_unsorted_shifts_interleaved_with_another_staff_have_a_daily_rest_violation` (ajouté au plan), postes dans le désordre et intercalés avec ceux d'un autre soignant : idée et test de moi. Vert dès le premier lancement ; vérifié en retirant le tri : il échoue. L'IA a cherché s'il faisait doublon avec les autres. Une fausse correction du test `test_unsorted_shifts_have_no_daily_rest_violation`, qui aurait gardé le regroupement par `defaultdict` et pris la valeur absolue de la durée de repos (`abs()`) au lieu de trier, passe tous les autres tests, et seul celui-ci la détecte. Le test `test_unsorted_shifts_have_no_daily_rest_violation` vérifie que le désordre ne crée pas d'infraction, celui-ci qu'il n'en masque pas.
- `test_rest_equal_to_lower_minimum_has_no_daily_rest_violation`, seuil abaissé à 11 heures : écrit seul. Mêmes postes que `test_rest_below_minimum_has_daily_rest_violation`, seul le seuil change. Vert dès le premier lancement, puisque le seuil était déjà un paramètre ; vérifié en écrivant `timedelta(hours=12)` en dur dans la règle : seul ce test échoue, les autres utilisant tous 12 heures. Nom corrigé pendant la revue. Ce test justifie le seuil en paramètre : 12 heures dans la fonction publique hospitalière, 11 heures pour les salariés de droit privé.
- Fonction `make_night` : écrite seul, sur une suggestion de l'IA. Les appels à `make_shift` avec `kind=ShiftKind.NIGHT` dépassaient 100 caractères ; chaque nuit tient maintenant sur une ligne.
- `test_empty_schedule_has_no_consecutive_nights_violation` et `test_nights_equal_to_maximum_have_no_consecutive_nights_violation`, planning vide et trois nuits (la limite) : écrits seul. La revue a relevé que la deuxième nuit était attribuée à un autre soignant, ce qui vidait le test de son sens, et a fait corriger les noms. Le test des trois nuits a été vérifié une fois la règle écrite : avec `>=` au lieu de `>`, il échoue.
- Règle des nuits consécutives : écrite seul, avant ses tests, au lieu du simple squelette prévu. Essayée par l'IA sur plusieurs plannings, elle contenait trois erreurs que les tests existants ne voyaient pas : le compteur comptait les paires de nuits et non les nuits (quatre nuits ne donnaient aucune infraction), le changement de soignant n'était pas géré (l'écart négatif entre la dernière nuit d'un soignant et la première du suivant passait pour une continuité), et la comparaison portait sur les heures au lieu des dates (une nuit commençant à 21 h cassait la série). Corrigées seul ; les deux conditions de remise à 1 réunies ensuite avec `or`.
- Fonction `make_consecutive_nights` : écrite seul avec une compréhension de liste, sur une suggestion de l'IA, pour ne pas répéter la création des séries de nuits.
- `test_nights_above_maximum_have_a_consecutive_nights_violation`, `test_each_night_above_maximum_has_a_consecutive_nights_violation`, `test_nights_separated_by_a_day_off_have_no_consecutive_nights_violation`, `test_nights_of_different_staff_have_no_consecutive_nights_violation` et `test_nights_starting_at_different_hours_have_a_consecutive_nights_violation` : écrits seul, après la règle. Pour compenser l'ordre inversé, chaque test a été vérifié en réintroduisant l'erreur qu'il vise. Cette vérification, faite d'abord par l'IA, a montré que deux tests ne pouvaient pas échouer (les nuits des deux soignants étaient séparées par un jour libre ; la nuit décalée commençait à 19 h, soit moins de 24 heures après la précédente) et qu'un troisième laissait deux jours sans nuit au lieu d'un. Données corrigées, vérifications rejouées.
- Fonction `make_consecutive_shifts` : écrite seul, sur une suggestion de l'IA, pour tester les heures avec des postes de jour. Des tests limités aux nuits n'auraient pas vu un filtre sur les nuits recopié depuis la règle précédente. `make_consecutive_nights` l'appelle désormais.
- `test_empty_schedule_has_no_weekly_hours_violation`, `test_hours_equal_to_maximum_have_no_weekly_hours_violation` et `test_hours_above_maximum_have_a_weekly_hours_violation`, puis la règle des heures hebdomadaires : tests écrits seul, d'abord contre un squelette qui renvoyait une liste vide. J'avais écrit la règle complète trop tôt ; je l'ai mise de côté jusqu'à l'échec du test au-delà du maximum. Plafond exprimé en `timedelta` (`max_duration`) plutôt qu'en nombre entier d'heures, pour accepter une valeur comme 35 h 30. Semaine calculée avec `isocalendar()` et lundi retrouvé avec `date.fromisocalendar()`, une approche plus sûre que la piste `weekday()` donnée par l'IA, car elle tient compte de l'année ISO. Série commencée un mardi, pour que l'assertion sur le lundi prouve quelque chose. La revue a fait aligner le code de la règle sur le plan, corriger un import `backend.planning_rules` ajouté par VS Code, et aligner le message sur celui des autres règles.
- Fonction `format_duration`, dans le module `formatting.py`, et ses tests dans `test_formatting.py` : écrits seul, au format HH:MM. Le besoin est venu du message de la règle hebdomadaire, car `str()` affiche 60 heures sous la forme « 2 days, 12:00:00 ». La revue a montré qu'aucun test ne vérifiait la gestion du signe : une version sans `abs()` passait les cinq premiers tests, parce que -36 heures tombent juste. Ajout de -1 h 30, qui attend « -01:30 ». Une condition qui évite « -00:00 » pour une durée négative de moins d'une minute, écrite sans test, a reçu le sien.
- `test_shifts_spread_over_two_weeks_have_no_weekly_hours_violation`, `test_shifts_of_different_staff_have_no_weekly_hours_violation`, `test_sunday_night_counts_in_the_week_it_starts` et `test_week_spanning_new_year_is_counted_as_one_week` : écrits seul, chacun vérifié en réintroduisant l'erreur visée (semaine retirée de la clé, soignant remplacé par une constante, semaine de fin au lieu de la semaine de début, année civile au lieu de l'année ISO). La revue a fait déplacer la série des deux semaines pour qu'elle traverse le week-end, ce qui détecte aussi des semaines commençant le dimanche (`strftime("%U")`). Elle a aussi fait corriger le test de la nuit du dimanche, qui ne contenait d'abord aucune nuit, puis une nuit du jeudi.
- `test_empty_schedule_has_no_day_off_request_violation`, puis le modèle `DayOffRequest` et le squelette de `check_day_off_requests` : écrits seul, test d'abord.
- `test_shift_on_requested_day_off_has_a_day_off_request_violation`, puis la règle des desiderata : écrits seul. Un second poste un autre jour, ajouté sur une remarque de la revue, empêche une règle qui signalerait tous les postes du soignant de passer. J'ai construit l'ensemble des jours travaillés et parcouru les demandes, à l'inverse de la piste de l'IA (ensemble des demandes, parcours des postes) : la règle donne donc une infraction par demande non respectée. La revue a relevé que la docstring disait « par poste » ; choix confirmé et fixé par `test_two_shifts_on_requested_day_off_have_a_single_violation`, vérifié en faisant parcourir les postes à la règle. Commentaires numérotés retirés, ainsi qu'un préfixe `f` inutile. La règle avait été oubliée dans le commit : la CI l'a signalé, avec deux tests rouges sur GitLab, et un commit de plus a corrigé.
- `test_day_off_request_of_another_staff_has_no_violation` et `test_night_ending_on_requested_day_off_has_no_violation` : écrits seul, vérifiés en retirant le soignant des couples, puis en datant le poste de sa fin. La revue a relevé que la demande du second test était d'abord au nom d'un autre soignant, ce qui le faisait passer pour une mauvaise raison.
- `test_default_config_matches_regulatory_thresholds`, puis `RulesConfig` et `DEFAULT_CONFIG` : écrits seul, test d'abord ; vérifié en changeant une valeur par défaut.
- `test_empty_schedule_has_no_violation`, puis le squelette de `check_schedule` : écrits seul. Essai fait à la demande de l'IA : avec `config=RulesConfig()` en valeur par défaut, pytest passe, mais ruff signale B008, car une valeur par défaut n'est évaluée qu'une fois ; remplacée par la constante `DEFAULT_CONFIG`. `requests` reçoit `()` et le type `Sequence`, qui accepte les listes comme les tuples.
- `test_schedule_combines_violations_of_all_rules_sorted_by_day`, puis `check_schedule` : données construites seul, un soignant par règle, avec deux infractions le même jour. Assertion par comparaison de triplets (jour, soignant, règle), technique proposée par l'IA. Deux dates attendues d'abord mal calculées (le premier poste au lieu du second, la première nuit au lieu de la quatrième), corrigées pendant la revue. La revue a aussi relevé que la clé de tri oubliait le code de la règle, ce que le test ne pouvait pas voir : j'ai ajouté une demande de repos pour créer deux infractions le même jour chez le même soignant. Le triplet correspondant avait d'abord été oublié ; la CI l'a signalé. Vérifié en retirant une règle, le tri, puis chaque critère de la clé.
- `test_schedule_uses_given_config` : écrit seul. Un soignant par seuil, chacun exactement à la limite de la configuration reçue (11 heures de repos, 4 nuits, 60 heures), alors que la configuration par défaut donnerait trois infractions. Vérifié en remplaçant tour à tour chaque seuil reçu par celui de `DEFAULT_CONFIG` : le test échoue à chaque fois.
- Nettoyage : `format_duration` dans le message de `check_daily_rest`, à la place des durées brutes (« -2 days, 12:00:00 »), et suppression de `test_socle.py`, devenu inutile.
- README et licence MIT : premier jet du README rédigé par l'IA à partir du code, relu, et exemple exécuté pour vérifier la sortie affichée.
- `test_two_nights_starting_the_same_day_count_as_one`, puis la correction de `check_consecutive_nights` : écrits seul, pour lever une limite que je trouvais dommage de laisser dans le README. Le test passait d'abord pour une mauvaise raison : le poste ajouté était un poste de jour, ignoré par la règle ; la revue l'a relevé. Un troisième cas dans la boucle, même soignant et même jour de début, passe à la paire suivante sans toucher au compteur. Vérifié en retirant ce cas : le test échoue. Les conditions ont ensuite été simplifiées avec deux variables locales, `same_staff` et `day_gap`, sur une suggestion de la revue.

## 2026-11-17 · Étape 2 : API Django REST Framework

- **Demandé à l'IA :** le cahier des charges de l'étape (mise en place de Django, contrat de l'API, liste des tests), un accompagnement pas à pas pour le premier test, car je découvrais Django et Django REST Framework, puis une revue de chaque push.
- **Proposé :**
  - les commandes de mise en place, avec les pièges connus : fichiers générés inutiles à supprimer, `db.sqlite3` à ignorer, reformatage par `black` s'il est installé ;
  - le contrat de l'API et les noms des dix tests, vérifiés par l'IA sur une implémentation de référence qu'elle ne m'a pas montrée ;
  - le premier test et la vue, expliqués ligne par ligne avec leurs équivalents Symfony : `APIView` pour le contrôleur, `Serializer` pour le DTO et ses contraintes, `APIClient` pour le `KernelBrowser`, `reverse()` pour la génération d'URL ;
  - le formatage et le tri des imports par ruff à chaque enregistrement dans VS Code ;
  - le premier jet de la section API du README, avec un exemple `curl` rejoué sur le serveur de développement.
- **Gardé / corrigé :**
  - Le cahier des charges oubliait que les fichiers générés par Django ne suivent pas le format de ruff (guillemets simples) : un `uv run ruff format .` après la génération a réglé le problème, et le plan a été corrigé.
  - La clé secrète générée par Django a été retirée de `settings.py` avant le premier commit : la clé est lue dans la variable d'environnement `DJANGO_SECRET_KEY`, avec une valeur de développement par défaut.
  - Pour `test_given_config_is_used`, j'ai testé les trois seuils au lieu du seul repos quotidien prévu par le plan, sur le modèle de `test_schedule_uses_given_config`.
  - VS Code ajoutait des imports `from backend.…`, qui échouent depuis `backend/` : corrigés deux fois, puis réglés par `python.analysis.extraPaths`.
  - La vérification `manage.py check` avait été placée après `uv cache prune` dans la CI : corrigée avec `git commit --amend` et `git push --force-with-lease`, sur ma branche.
  - `test_invalid_config_is_rejected` envoyait la chaîne `"0"` au lieu de l'entier `0` : corrigé dans le commit du test lui-même, avec `git commit --fixup` et `git rebase --autosquash`.
  - La revue finale de la merge request, faite en envoyant à l'API des requêtes absentes des tests, a trouvé deux entrées acceptées à tort : une heure avec décalage, convertie en UTC sans prévenir (un poste commençant le 2 novembre à 0 h 30 passait au 1er novembre et échappait à une demande de repos), et des durées négatives dans `config`, qui empêchaient les règles de se déclencher. Deux tests et deux corrections ont suivi.
- **Vérifié par :** ruff, `manage.py check` et pytest en local, le pipeline de la merge request à chaque push, la réintroduction de l'erreur visée par chaque test, l'exemple `curl` du README rejoué sur `runserver`, et des requêtes envoyées à la main pendant la revue finale.
- **Bilan :** une route, une vue et cinq serializers, couverts par douze tests d'API ; 53 tests en tout. Le moteur n'a pas changé : l'API ne fait que l'appeler.
  - Ce qui a bien marché : le test d'abord, cette fois sans exception, chaque commit de code suivant le test qui l'a demandé ; une vue mince, qui laisse les règles au moteur : le contrôle « un poste finit après son début » reste écrit à un seul endroit, dans `Shift`, et l'API renvoie son message.
  - Ce qui a moins bien marché : des commandes lancées depuis la racine du dépôt au lieu de `backend/` (`ModuleNotFoundError`, `manage.py` introuvable) ; une assertion qui dépendait du texte exact d'un message de DRF ; un push dans le désordre, le code avant son test, remis en ordre avec `git reset` et `git restore --source` ; un push rouge, faute d'avoir lancé pytest en local avant.
- **Appris :**
  - `startproject config .` : le point final place `manage.py` directement dans le dossier courant.
  - `INSTALLED_APPS` joue le rôle de `config/bundles.php`.
  - Une `APIView` a une méthode par verbe HTTP ; les autres verbes reçoivent un 405 sans rien écrire.
  - La méthode `validate()` d'un serializer peut renvoyer un objet du domaine : la vue reçoit des `Shift` prêts à l'emploi.
  - Une erreur levée dans `validate()` arrive dans `non_field_errors`, et les erreurs d'une liste imbriquée sont rangées par index, sous forme de chaîne (`"0"`).
  - `required=False` avec `default=list` : `list` est appelée à chaque requête, ce qui donne une liste neuve à chaque fois.
  - `source="category.value"` choisit ce que le serializer lit sur l'objet.
  - `IntegerField` accepte `"0"` et le convertit : un test doit envoyer le type prévu par le contrat.
  - `USE_TZ = False` : avec `True`, DRF convertirait les dates reçues en dates avec fuseau, que Python refuse de comparer aux dates sans fuseau du moteur.
  - `raise … from error` garde l'exception d'origine (règle B904 de ruff).
  - Une fixture pytest est injectée d'après le nom du paramètre du test.
  - `response.json()` est une méthode ; `response.content` donne le corps brut.
  - pytest capture la sortie : un `print` placé après la ligne qui lève une exception ne s'exécute jamais, et l'option `-s` affiche les autres.
  - Les messages de DRF en français contiennent des espaces insécables : vérifier le nom du champ en faute est plus solide que comparer le texte.
  - `git commit --fixup` et `git rebase -i --autosquash` corrigent un commit plus ancien que le dernier ; `--force-with-lease` ne sert que sur ma propre branche, jamais sur `main`.
  - `git push -o merge_request.create` crée la merge request depuis le terminal.
  - Le sixième argument de position de `datetime` est la seconde : `tzinfo` se passe par son nom.
  - `git reset <commit>` sans option déplace la branche et garde les fichiers tels quels ; `git restore --source=<commit>` reprend un fichier depuis un autre commit.
  - Une seule requête peut vérifier plusieurs champs, puisque DRF renvoie toutes les erreurs à la fois ; `pytest.mark.parametrize`, l'équivalent des data providers de PHPUnit, sert quand les cas ne tiennent pas dans une requête.
  - Le formatage et les corrections de ruff à l'enregistrement dans VS Code (`formatOnSave`, `codeActionsOnSave`), comme PHP CS Fixer lancé à chaque sauvegarde.

### Tests

- `test_empty_schedule_returns_no_violation`, planning vide : écrit avec l'IA, pas à pas (fixture `api_client`, `reverse()`, envoi en JSON). Il a fait naître les réglages de pytest-django, la route et la vue.
- `test_get_is_not_allowed`, requête GET : vert dès le premier lancement, puisque `APIView` refuse seule les méthodes qu'elle ne définit pas. La première version envoyait un POST ; la revue l'a relevé avant le commit. Vérifié en ajoutant une méthode `get()` à la vue : il échoue.
- `test_missing_shifts_is_rejected`, requête sans `shifts` : a fait naître `CheckScheduleSerializer`. Vérifié en rendant `shifts` facultatif : il échoue.
- `test_daily_rest_violation_is_returned_as_json`, deux postes séparés de 11 heures : comparaison du JSON complet de la réponse. A fait naître `ShiftSerializer`, `ViolationSerializer` et la fonction `shift_payload`. Vérifié en renvoyant l'enum au lieu de sa valeur (`source="category"`) : il échoue.
- `test_unknown_shift_kind_is_rejected`, type de poste « soir » : vert dès le premier lancement, grâce au `ChoiceField` déjà en place. L'assertion comparait d'abord le message exact de DRF, avec ses espaces insécables ; elle vérifie maintenant que l'erreur porte sur le champ `kind`. Vérifié en remplaçant le `ChoiceField` par un `CharField` : il échoue, car l'erreur vient alors du modèle et non plus du champ.
- `test_shift_ending_before_its_start_is_rejected`, poste qui finit avant de commencer : la `ValueError` du modèle n'était pas interceptée, et le test échouait sur l'exception, qui aurait donné une erreur 500 en production. A fait naître le `try`/`except` de `ShiftSerializer`, qui la transforme en erreur 400 avec le message du modèle.
- `test_day_off_requests_are_used`, poste un jour de repos demandé : a fait naître `DayOffRequestSerializer` et la fonction `day_off_payload`. Vérifié en ne transmettant plus les demandes au moteur : il échoue.
- `test_given_config_is_used`, un soignant par seuil, chacun exactement à la limite de la configuration reçue : a fait naître `RulesConfigSerializer`. Vérifié en remplaçant la configuration reçue par `DEFAULT_CONFIG`, puis chaque seuil un par un : il échoue à chaque fois.
- `test_partial_config_keeps_other_defaults`, seul le repos quotidien est fourni et quatre nuits consécutives donnent toujours une infraction : vert dès le premier lancement. Vérifié en donnant une valeur par défaut de 99 nuits au champ du serializer : il échoue.
- `test_invalid_config_is_rejected`, zéro nuit consécutive autorisée : a fait naître `min_value=1`. Vérifié en retirant `min_value` : il échoue.
- `test_shift_with_time_zone_is_rejected`, poste dont les heures portent `+01:00` : ajouté après la revue finale. A fait naître `input_formats` sur `start` et `end`. Il ne vérifiait d'abord que `start` : la revue a montré qu'en retirant `input_formats` de `end`, il passait toujours. D'où une seconde assertion. Vérifié en retirant `input_formats` de chaque champ : il échoue.
- `test_negative_duration_config_is_rejected`, repos minimum et durée hebdomadaire négatifs : ajouté après la revue finale. Les deux champs sont envoyés dans la même requête, et le test vérifie que chacun reçoit son erreur. A fait naître `min_value=timedelta(0)` sur les deux `DurationField`. Vérifié en retirant `min_value` d'un champ, puis de l'autre : il échoue à chaque fois.

## 2026-11-17 · Étape 3 : persistance avec PostgreSQL

- **Demandé à l'IA :** le cahier des charges de l'étape (Docker Compose, modèles, contraintes en base, endpoints de lecture, admin), puis un accompagnement test par test, avec une revue de chaque push.
- **Proposé :**
  - le `compose.yaml` de PostgreSQL 18 (volume monté sur `/var/lib/postgresql`, nouveau chemin depuis l'image 18 ; port limité au poste ; `healthcheck` avec `pg_isready`) et le service PostgreSQL de la CI ;
  - les trois modèles, leurs contraintes et la conversion `to_engine()` vers les objets du moteur, qui ne sait toujours rien de Django ;
  - trois pièges relevés par l'IA sur une implémentation de référence : `TSTZRANGE` et non `TSRANGE`, puisque Django crée des colonnes `timestamp with time zone` ; l'extension `btree_gist`, à ajouter à la main dans la migration de la contrainte d'exclusion ; la `condition` de cette contrainte, sans laquelle la validation de l'admin lève une `DataError` ;
  - les extensions VS Code YAML et Container Tools, le jeu de données de démonstration et le premier jet de la section « Base de données » du README.
- **Gardé / corrigé :**
  - Le plan faisait créer l'application `schedules` dans le commit de socle : ses fichiers générés, aux imports inutilisés, auraient fait échouer `ruff check`. L'application est née avec le premier modèle. Le plan affirmait aussi que `startapp` génère des fichiers au format de ruff : c'était faux, `black`, installé dans l'espace de travail de l'IA, avait reformaté sa référence. J'ai corrigé moi-même les apostrophes de `apps.py`.
  - Mon bloc `DATABASES` n'avait pas été remplacé : `migrate` a recréé `db.sqlite3` et y a mis les tables. Trouvé en affichant `connection.vendor`.
  - Ajoutés au plan pendant l'étape : `test_staff_code_cannot_be_stored_twice`, proposé par l'IA, `test_single_day_period_is_accepted`, de moi, et trois tests pour l'affichage des modèles.
  - Deux migrations oubliées dans leur commit, la `0002` puis la `0009` : `makemigrations --check` les a signalées dans la CI, et je les ai ajoutées par amend. Les contrôles de la CI sont maintenant dans un alias, `verif`, lancé avant chaque commit.
  - Le commit de l'admin ne faisait pas passer son test : le `__str__` de `StaffMember` était arrivé un commit plus tard. Poussés ensemble, les commits n'avaient été testés par la CI que sur le dernier. J'ai réécrit l'historique de la branche pour que chaque commit de code passe seul.
- **Vérifié par :** ruff, `manage.py check`, `makemigrations --check` et pytest en local et dans la CI, avec PostgreSQL 18 en service ; la réintroduction de l'erreur visée par chaque test vert dès son premier lancement, dans la migration quand l'erreur porte sur une contrainte ; la démonstration du README, rejouée par l'IA sur mon code dans une base neuve (`migrate`, `loaddata`, `runserver`, `curl`).
- **Bilan :** trois modèles, quatre contraintes en base, trois endpoints de lecture et l'admin, couverts par 23 nouveaux tests ; 76 tests en tout. Le moteur n'a pas changé.
  - Ce qui a bien marché : les deux limites ouvertes depuis l'étape 1, les chevauchements et les demandes en double, sont réglées pour les données enregistrées, par la base elle-même ; la contrainte d'exclusion, propre à PostgreSQL, justifie le choix de cette base ; chaque test vert d'emblée a été vérifié.
  - Ce qui a moins bien marché : les migrations oubliées ; plusieurs commits poussés d'un coup, ce qui a caché un commit rouge ; des erreurs de copier-coller dans les tests (`Shift.objects.get` pour relire une demande de repos) et dans les modèles (`models.Mode`, `CharFiled`, une annotation `-> engine.Shift` sur la conversion d'une demande) ; une première vue des infractions qui reprenait `CheckScheduleSerializer`, lequel valide un corps JSON absent d'un GET.
- **Appris :**
  - Un modèle Django hérite de `models.Model` ; ses champs sont des attributs de classe, et ce qui concerne la table entière (tri, contraintes) va dans sa classe `Meta`.
  - `makemigrations` écrit une migration à chaque changement de modèle, même pour une option sans effet en base comme `ordering` ; elle se commite avec le modèle.
  - Une migration est un fichier Python qu'on peut modifier, comme une migration Doctrine : `BtreeGistExtension()` doit y précéder la contrainte d'exclusion.
  - Sur PostgreSQL, Django crée des colonnes `timestamp with time zone` même avec `USE_TZ = False`, et règle le fuseau de la connexion sur `TIME_ZONE`.
  - `CheckConstraint` et `UniqueConstraint` sont dans `django.db.models`, `ExclusionConstraint` dans `django.contrib.postgres` ; depuis Django 6.0, une `CheckConstraint` prend `condition` et non `check`.
  - `F("start")` désigne une colonne de la même ligne ; `start__date__range` filtre sur la date d'une colonne de date et heure, bornes incluses.
  - Un `QuerySet` personnalisé, branché par `as_manager()`, joue le rôle des méthodes d'un repository Doctrine ; `select_related` ajoute une jointure et supprime le N+1.
  - `pytest.mark.django_db` donne accès à la base, dans une transaction annulée après chaque test ; une `IntegrityError` casse cette transaction, donc le test doit s'arrêter là.
  - pytest-django fournit `admin_client` et `django_assert_num_queries` ; une fixture s'injecte par le nom du paramètre et ne s'importe jamais ; `conftest.py` partage les fixtures entre les fichiers de tests.
  - Un `ModelSerializer` déduit ses champs du modèle, à condition que `fields` soit dans sa `Meta` ; `SlugRelatedField` affiche une clé étrangère par un autre champ que son identifiant ; une `ValidationError` levée dans `get_queryset()` donne une réponse 400.
  - `full_clean()` vérifie les contraintes en Python avant l'enregistrement, et c'est ce que fait l'admin ; `violation_error_message` remplace le message par défaut.
  - Deux chaînes écrites l'une après l'autre sont collées par Python, mais une virgule entre elles crée un tuple.
  - `return a, b` renvoie un tuple que l'appelant décompose avec `start, end = ...` ; `self` ne s'annote jamais.
  - `git rebase --autostash` met de côté les modifications en cours le temps du rebase.
  - Plusieurs commits poussés d'un coup ne sont testés par la CI que sur le dernier.

### Tests

- `test_stored_shift_converts_to_engine_shift`, une nuit enregistrée et relue depuis la base : écrit pas à pas avec l'IA. A fait naître l'application `schedules`, `StaffMember`, `Shift`, `to_engine()` et la première migration. La revue du modèle a relevé l'héritage de `models.Model` oublié, `CharFiled`, `engine.ShiftKind()` appelé au lieu d'être parcouru, un `@property` sur `to_engine`, puis `models.Mode`.
- `test_shift_ending_before_its_start_cannot_be_stored` : a fait naître la `CheckConstraint`.
- `test_staff_code_cannot_be_stored_twice` : a fait naître `unique=True` sur le code, qui sert de `staff_id` au moteur.
- `test_stored_day_off_request_converts_to_engine_request` : a fait naître `DayOffRequest`. Le test relisait d'abord la demande avec `Shift.objects.get` : corrigé avant le code.
- `test_day_off_request_cannot_be_stored_twice` : a fait naître la `UniqueConstraint`.
- `test_overlapping_shifts_of_the_same_staff_cannot_be_stored` : a fait naître l'`ExclusionConstraint`, la fonction `TsTzRange` et l'extension `btree_gist`. Une variable inutilisée, signalée par ruff, a été retirée par un fixup.
- `test_back_to_back_shifts_can_be_stored` : vert dès le premier lancement. Vérifié en écrivant `RangeBoundary(inclusive_upper=True)` dans la migration : il échoue.
- `test_overlapping_shifts_of_different_staff_can_be_stored` : vert dès le premier lancement. Vérifié en retirant `("staff", "=")` de la migration : il échoue.
- Remaniement, fixtures `api_client` et `nurse` déplacées dans `conftest.py` : aucune assertion modifiée.
- `test_staff_members_are_listed`, soignants créés dans le désordre pour que le tri compte : a fait naître `StaffMemberSerializer`, `StaffMemberListView` et le tri par code. Vérifié en inversant le tri : il échoue. Retirer le tri ne suffit pas : PostgreSQL peut renvoyer le bon ordre par hasard.
- `test_shifts_of_the_period_are_listed` : a fait naître `PeriodSerializer`, `StoredShiftSerializer`, `starting_between()`, `ShiftListView` et le tri des postes. La liste `fields` était d'abord hors de la `Meta`. Vérifié en inversant le tri, puis avec `start__range` au lieu de `start__date__range` : il échoue à chaque fois.
- `test_period_is_required` : vert dès le premier lancement. Vérifié en passant les deux champs à `required=False` : il échoue.
- `test_period_ending_before_its_start_is_rejected` : a fait naître `validate()` dans `PeriodSerializer`.
- `test_single_day_period_is_accepted` : idée et test de moi, pour fixer la borne. Vérifié en remplaçant `<` par `<=` : il échoue.
- Remaniement, fonction `store_shift` dans les tests de l'API : aucune assertion modifiée.
- `test_stored_violations_of_the_period_are_returned` : a fait naître `StoredViolationsView`. Ma première version reprenait `CheckScheduleSerializer` et jetait la liste des postes convertis : corrigée avant le commit.
- `test_stored_day_off_requests_are_used` : a fait naître `between()` et la transmission des demandes au moteur.
- `test_violations_ignore_shifts_outside_the_period` : vert dès le premier lancement. Vérifié en remplaçant `starting_between()` par `Shift.objects.all()` dans la vue : il échoue. Il fixe aussi une limite notée dans le README.
- `test_violations_are_computed_with_two_queries` : huit requêtes avant le code ; a fait naître les deux `select_related`. La première version ne créait aucune demande de repos, et le `select_related` des demandes n'était donc pas couvert : trouvé par l'IA en le retirant, corrigé par un fixup. Vérifié en retirant chaque `select_related` : il échoue à chaque fois.
- `test_admin_lists_stored_shifts` : a fait naître `admin.py`, la route `admin/` et le `__str__` de `StaffMember`. La fixture `admin_client` était d'abord utilisée sans être en paramètre du test.
- `test_staff_member_is_displayed_with_its_code_and_name`, `test_shift_is_displayed_with_its_staff_kind_and_slot` et `test_day_off_request_is_displayed_with_its_staff_and_day` : ajoutés pour les `__str__` des modèles. Le premier, vert d'emblée, a été vérifié en changeant le format ; les deux autres ont fait naître leur `__str__`. Celui des postes renvoyait d'abord un tuple, à cause d'une virgule entre deux f-strings.
- `test_overlapping_shift_is_reported_by_validation` : a fait naître le message de la contrainte d'exclusion.
- `test_shift_ending_before_its_start_is_reported_by_validation` : échouait sur une `DataError` de PostgreSQL ; a fait naître la `condition` de la contrainte d'exclusion et le message de la `CheckConstraint`. Vérifié en retirant chacun : il échoue à chaque fois.

## 2026-11-19 · Étape 4 : front React et TypeScript

- **Demandé à l'IA :** le cahier des charges de l'étape (socle Vite, outils, tests de composants, job de CI), puis un accompagnement test par test, avec les équivalences Angular, et une revue de chaque push.
- **Proposé :**
  - le socle : le modèle `react-ts` de Vite 8, avec TypeScript 7 et oxlint (typescript-eslint ne prend pas encore en charge TypeScript 7), Prettier, Vitest avec jsdom et Testing Library, le proxy de `/api` vers Django, Node 24 dans la CI et dans `.nvmrc` ;
  - les extensions VS Code Oxc, Prettier et Vitest, et le formatage à l'enregistrement pour TypeScript et CSS ;
  - le job `frontend` de la CI, avec un cache npm ;
  - trois pièges de dates relevés sur une implémentation de référence : `new Date("2026-11-02")` lit minuit UTC, `getDay()` vaut 0 le dimanche, et une addition en millisecondes se trompe d'un jour au changement d'heure. D'où le fuseau `Europe/Paris` fixé dans la configuration de Vitest : la CI tourne en UTC, et sans lui elle ne verrait pas ce dernier bug ;
  - les fonctions de test `cellOf`, `mockApi` (une 404 avec un corps JSON, comme DRF) et `weekResponses` ;
  - `App.css`, vérifié dans un navigateur avec Playwright sur l'API réelle, la capture du README et le premier jet de la section « Le front ».
- **Gardé / corrigé :**
  - Prettier a réindenté `.vscode/settings.json` sur deux espaces : hors de `frontend/`, il ne trouvait pas sa configuration. Un `.editorconfig` à la racine fixe l'indentation des fichiers de `.vscode`.
  - `weekDays` attendait un lundi sans le vérifier. J'ai demandé pourquoi. Parmi les options comparées (lever une erreur, ramener la date à son lundi, un type marqué), j'ai gardé la deuxième, avec son test.
  - Les messages d'une cellule passaient par l'attribut `title`, invisible sur un écran tactile. J'ai proposé de les afficher au clic. Sur les trois solutions comparées, la Popover API n'est pas gérée par jsdom, et une fenêtre pilotée par l'état React aurait refait à la main ce que le navigateur sait faire. J'ai gardé un élément `<details>` ; la Popover API est notée comme évolution.
  - L'IA avait jugé trop lourd de tester le drapeau `ignore` de l'effet, qui écarte une réponse arrivée après un changement de semaine. J'ai demandé pourquoi ne pas le faire : deux tests le couvrent maintenant, avec une réponse que le test libère au moment qu'il choisit.
  - L'IA avait d'abord pris le message comme clé des éléments de liste. En relisant le moteur, elle a trouvé que deux infractions peuvent avoir le même message : la clé est devenue la position, avec deux tests qui espionnent les avertissements de React.
  - Plusieurs explications de l'IA ont dû être corrigées en route : une mutation de `mondayOf` qui faisait aussi échouer le test du mercredi, un bug d'heure d'été annoncé « un lundi sur deux » alors qu'il ne touche que deux semaines par an, et un ordre des infractions de l'API décrit à tort comme groupé par règle. J'ai aussi relevé un commentaire de plus de 100 caractères dans son code : Prettier ne coupe pas les commentaires, et oxlint ne mesure pas les lignes.
  - Mes erreurs de commit : un `git add` lancé depuis `frontend/` (la commande proposée oubliait le `cd ..`), un test commité alors que l'éditeur n'avait pas enregistré la bonne version (un doublon, corrigé par un fixup et poussé en deux temps pour que la CI montre le rouge), deux blocs `describe` pour la même fonction, et des messages de commit qui décrivaient la fonction plutôt que le test.
  - Node 20 sur un de mes deux postes : mis à jour en 24, comme la CI.
- **Vérifié par :** `npm run check` (oxlint, Prettier, Vitest, puis le build avec `tsc -b`) en local et dans la CI ; un pipeline rouge pour chaque commit de test qui précède son code ; la réintroduction de l'erreur visée par chaque test vert dès son premier lancement ; chaque commit rejoué par l'IA ; l'application lancée avec Django et les données de démonstration, puis contrôlée avec Playwright : pas de défilement horizontal en 1 280 et en 800 pixels de large, accès au clavier, console du navigateur sans erreur.
- **Bilan :** cinq fichiers de code et 33 tests Vitest (12 sur les dates, 9 sur la grille, 3 sur la liste, 9 sur la page), soit 109 tests avec ceux du backend, qui n'a pas changé.
  - Ce qui a bien marché : le rouge de chaque test visible dans la CI ; des tests qui cherchent les éléments par leur rôle, comme un lecteur d'écran ; le fuseau fixé dans la configuration, qui rend le test du changement d'heure utile dans la CI ; trois améliorations venues de mes questions (le lundi de `weekDays`, l'affichage au clic, les tests du drapeau `ignore`).
  - Ce qui a moins bien marché : des commits faits depuis le mauvais dossier ou avec un fichier non enregistré ; un commit annexe, le script `check`, glissé entre un test rouge et son code ; des explications de l'IA à corriger plusieurs fois.
  - Une limite apparue en fin d'étape : la liste des infractions affiche le code du soignant (« Soignant nurse-1 »), alors que la grille affiche son nom. Le moteur ne connaît que les codes. Une merge request à part retirera le soignant des messages, et le front présentera lui-même le nom et le jour.
- **Appris :**
  - TypeScript compare les types par leur structure : `type IsoDate = string` documente, mais n'empêche rien. `import type` importe un type seul, effacé à la compilation.
  - Une union de chaînes (`"jour" | "nuit"`) joue le rôle d'un enum PHP, et `Record<StoredShift["kind"], string>` oblige à donner un libellé pour chaque valeur.
  - `as T` est une promesse faite au compilateur : rien ne vérifie le JSON à l'exécution.
  - En JavaScript, les mois commencent à 0, `getDate()` donne le jour du mois et `getDay()` le jour de la semaine. `Date` est modifiable, et `setDate()` déborde sur le mois suivant, comme `mktime`.
  - `toISOString()` écrit l'heure UTC. Un formateur `Intl.DateTimeFormat` coûte cher à construire, d'où une constante du module.
  - `Array.from({ length: 7 }, …)` remplit un tableau, alors que `new Array(7).map(…)` laisse des cases vides ; `map(parseInt)` passe la position comme base.
  - Un composant React est une fonction qui renvoie du JSX. `className` remplace `class`, `key` joue le rôle du `track` d'Angular, et la position convient comme clé pour une liste qui ne contient que du texte.
  - `{condition && …}` affiche `0` quand la condition est un nombre nul : il faut un vrai booléen.
  - `useState` avec une fonction n'appelle cette fonction qu'au premier rendu ; plusieurs `setX` dans un même gestionnaire d'événement ne donnent qu'un rendu.
  - `useEffect` relance son effet quand une dépendance change, après avoir appelé le nettoyage de l'effet précédent. Le `StrictMode` lance chaque effet deux fois en développement.
  - `fetch` ne lève aucune erreur sur une réponse 404 ou 500 : c'est à nous de lire `response.ok`.
  - Testing Library : `getBy` quand l'élément doit être là, `queryBy` pour une absence, `findBy` pour attendre ; `within` limite la recherche à un élément. `<summary>` n'a pas de rôle pour Testing Library, et `toBeVisible()` tient compte d'un `<details>` fermé.
  - `userEvent.click` s'attend avec `await` ; `act` est nécessaire quand le test résout lui-même une promesse qui met à jour l'affichage.
  - Une promesse dont on garde la fonction `resolve` permet au test de choisir le moment d'une réponse.
  - Un espion sur `console.error` rend visible un avertissement de React, qui sinon ne fait échouer aucun test.
  - Vitest sort en erreur s'il ne trouve aucun test. Le serveur TypeScript de VS Code peut garder un état périmé : c'est `npm run build` qui fait foi.
  - `git push --force-with-lease origin HEAD~1:feat/front` pousse un seul commit, pour que la CI teste le commit de test avant celui du code.

### Tests

- Hors tests : le socle, les réglages de VS Code et le `.editorconfig`, le script `npm run check`, `App.css`, et un commentaire sur les clés des listes.
- `toIsoDate › pads the month and the day with zeros` : premier test, arrivé avec le job `frontend` de la CI. Rouge d'abord sur le module absent ; le rouge sur la valeur a été vérifié avec `toISOString()`, qui donne le 4 janvier à Paris.
- `isIsoDate › accepts an existing day` : a fait naître `isIsoDate` et la fonction interne `toDate`.
- `isIsoDate › rejects a malformed or impossible day` : vert dès le premier lancement. Vérifié avec `value.length === 10` : il échoue sur le 30 février. Placé d'abord dans un second bloc `describe`, fusionné par amend.
- `mondayOf › returns the Monday of a Wednesday` : a fait naître `mondayOf` et la fonction interne `addDays`.
- `mondayOf › returns the day itself for a Monday` : vert dès le premier lancement. Vérifié en cherchant le lundi strictement précédent. La mutation du plan, retirer le `% 7`, faisait aussi échouer le test du mercredi.
- `mondayOf › returns the previous Monday for a Sunday` : vert dès le premier lancement. Vérifié avec `getDay() - 1` : le dimanche avance au lundi suivant.
- `weekDays › returns the seven days from Monday to Sunday` : a fait naître `weekDays`.
- `weekDays › starts on the Monday of the given day's week` : ajouté après ma question ; rouge sur la valeur, puis `weekDays` passe par `mondayOf`.
- `weekDays › crosses the end of a month` : vert dès le premier lancement. Vérifié en ajoutant les jours sur la chaîne : il obtient le 36 novembre.
- `addWeeks › goes back one week across the spring clock change` : rouge sur la valeur avec une addition en millisecondes (le 22 mars au lieu du 23), puis `addWeeks` passe par `addDays`. Avec `TZ=UTC` et sans le fuseau de la configuration, la version en millisecondes passe à tort.
- `formatDayHeader › writes the short weekday, the day and the month` : a fait naître la constante `Intl.DateTimeFormat`. J'y vérifie les sept jours de la semaine.
- `formatDate › writes the day, the month and the year` : a fait naître `formatDate`.
- `WeekGrid › shows one column per day of the week` : a fait naître le composant, son en-tête et les types de `api.ts`.
- `WeekGrid › shows one row per staff member, in the given order` : Bruno avant Alice. Vérifié en ajoutant un tri par nom : il échoue.
- `WeekGrid › shows a shift in the cell of its staff member and start day` : a fait naître les cellules et `shiftLabel`. Vérifié en retirant tour à tour la condition sur le soignant et celle sur le jour.
- `WeekGrid › shows a night in the cell of the day it starts` : vert dès le premier lancement. Vérifié avec `shift.end.startsWith(day)`.
- `WeekGrid › marks the cell of a violation` : a fait naître la classe `violation`, d'abord avec les messages dans l'attribut `title`, retiré ensuite.
- `WeekGrid › does not mark the cells of another day or another staff member` : vert dès le premier lancement. Vérifié en retirant tour à tour les deux conditions du filtre.
- `WeekGrid › shows the messages of a violation when its cell is clicked` : ajouté après ma proposition ; a fait naître le `<details>`. Vérifié aussi avec `<details open>` : il échoue avant le clic.
- `WeekGrid › writes the number of violations in the plural` : a fait naître `violationCount`.
- `WeekGrid › lists two identical messages of the same cell` : rouge sur l'avertissement de React ; la clé est devenue la position.
- `ViolationList › lists the messages of the violations, in the given order` : a fait naître le composant. Vérifié en ajoutant un tri par jour.
- `ViolationList › says when the week has no violation` : a fait naître le message de semaine vide. Vérifié avec une liste toujours affichée.
- `ViolationList › lists two identical messages` : vert dès le premier lancement. Vérifié avec le message comme clé.
- `App › shows the week of the initial date` : a fait naître `fetchWeekSchedule`, l'état, l'effet et la lecture de `?date=` dans `main.tsx`.
- `App › shows a loading message until the week arrives` : ajouté pendant l'étape. Vérifié avec un message toujours affiché.
- `App › loads the next week` : a fait du lundi un état, avec le bouton « Semaine suivante ».
- `App › hides the previous week while the next one loads` : ajouté pendant l'étape, avec une réponse qui n'arrive jamais ; a fait naître la remise à zéro du planning au changement de semaine.
- `App › loads the previous week` : écrit par moi, depuis le lundi 9 novembre. Le premier commit contenait un doublon du test précédent : corrigé par un fixup.
- `App › shows an error when the API fails` : a fait naître le contrôle de `response.ok` et l'état d'erreur. Le rouge montrait le JSON d'erreur de DRF arrivé dans la grille (`staff.map is not a function`).
- `App › clears the error when another week loads` : ajouté pendant l'étape ; a fait naître la remise à zéro de l'erreur.
- `App › ignores the late answer of a week that is no longer shown` : ajouté après ma question. Vérifié en retirant le drapeau `ignore` du `.then`.
- `App › ignores the late failure of a week that is no longer shown` : ajouté avec le précédent. Vérifié en retirant le drapeau du `.catch`.

## 2026-11-25 · Étape 4 bis : messages des infractions

- **Demandé à l'IA :** pourquoi la liste des infractions affiche le code du soignant alors que la grille affiche son nom, et comment relier les deux ; puis le cahier des charges de la correction et un accompagnement test par test, avec une revue de chaque push.
- **Proposé :**
  - le principe : un message décrit l'infraction, sans le soignant ni le jour, qui sont déjà dans les champs `staff_id` et `day` ; chaque client les présente à sa façon. D'où quatre messages plus courts, par exemple « Repos de 11:00 inférieur à 12:00. » au lieu de « Soignant nurse-1 : repos de 11:00 inférieur à 12:00. » ;
  - un test de message par règle : `test_rules.py` n'en vérifiait aucun, et seul le message du repos quotidien était contrôlé, à travers deux tests d'API qui comparent le JSON complet ;
  - le format des lignes de la liste, « **Alice Martin**, mar. 03/11 : Repos de 11:00 inférieur à 12:00. », avec le nom retrouvé dans une `Map` construite à partir de la liste des soignants, et l'affichage du code quand un soignant est absent de cette liste ;
  - un piège relevé sur une implémentation de référence, partie de `main` : avec le nouveau format de ligne, le test `App › ignores the late answer of a week that is no longer shown` ne détectait plus l'oubli du drapeau `ignore`. Il cherchait le message tardif avec `queryByText`, qui ne lit que le texte propre d'un élément ; une fois le nom placé dans un `<strong>`, ce texte commence par la virgule, et le message n'y est jamais trouvé. D'où son renforcement avant toute modification de `ViolationList` ;
  - la mise à jour du README : l'exemple Python affiche aussi `staff_id`, les deux réponses JSON sont rejouées et la capture refaite, sur un code identique à celui de la branche, et une phrase explique ce que contient un message.
- **Gardé / corrigé :**
  - Une merge request à part, à ma demande : le changement touche le contrat de l'API, et la MR du front était terminée.
  - Les deux choix proposés, gardés tels quels : le format de ligne, et l'affichage du code d'un soignant inconnu, avec son test. Ce cas ne se produit pas avec les données enregistrées, puisque la liste contient tous les soignants ; le repli évite une ligne qui commencerait par une virgule si les deux listes divergeaient un jour.
  - L'IA a relevé deux parenthèses devenues inutiles autour de messages qui tiennent maintenant sur une ligne. Je les ai retirées dans un commit à part, sans test, puisque le comportement ne change pas.
  - Les messages des données de test de `WeekGrid` sont passés au nouveau format dans un commit à part. Ils ne changeaient pas le résultat des tests, mais montraient un format que l'API ne produit plus.
  - Prettier a laissé une ligne JSX de 103 caractères dans un commit intermédiaire : il ne respecte pas toujours la largeur fixée quand il répartit du texte JSX. Le commit suivant l'a recoupée en deux lignes.
  - La commande `git grep` proposée par l'IA pour vérifier qu'il ne restait plus d'ancien message était trop large : elle trouvait aussi la docstring d'une fixture, « Soignant nurse-1, enregistré en base. », qui n'est pas un message.
  - Mon premier commit du journal contenait celui de mon plugin Sylius : les deux fichiers s'appelaient `NOTES-IA.md` dans mon dossier de téléchargements, et j'ai copié le mauvais. La revue l'a vu avant la fusion. J'ai remplacé le fichier par un amend, puis poussé avec `--force-with-lease` sur ma branche. Depuis, l'IA nomme chaque fichier qu'elle m'envoie d'après son projet.
  - J'ai demandé pourquoi fusionner les merge requests sur le site de GitLab plutôt qu'en ligne de commande : j'ai installé glab, la CLI de GitLab. Elle servira à passer la MR !6 en prête et à la fusionner.
- **Vérifié par :** ruff, `manage.py check`, `makemigrations --check`, pytest et `npm run check` en local et dans la CI ; un pipeline rouge pour chaque commit de test qui précède son code, six en tout ; la réintroduction de l'erreur visée par le test renforcé d'`App`, vert dès son premier lancement ; le cahier des charges vérifié d'abord sur la référence de l'IA, dont le code est identique à celui de la branche à la fin de l'étape ; les mutations de l'ordre de la liste et de la clé par position, rejouées après le changement de format et toujours détectées ; la page contrôlée avec Playwright sur les données de démonstration, console du navigateur sans erreur.
- **Bilan :** quatre messages raccourcis côté back, et une liste qui nomme le soignant et le jour de chaque infraction. 6 nouveaux tests (4 côté back, 2 côté front), un test renforcé et 5 tests adaptés ; 115 tests en tout, 80 côté back et 35 côté front.
  - Ce qui a bien marché : une étape née d'une de mes questions ; le rouge de chaque test visible dans la MR ; le piège du test d'`App` trouvé sur la référence avant de toucher à mon code ; des commits courts, un par intention, y compris pour les changements sans effet sur les tests.
  - Ce qui a moins bien marché : deux parenthèses oubliées, à retirer dans un commit de plus ; une commande de vérification de l'IA à corriger ; le journal d'un autre projet commité à la place de celui-ci, alors que `git diff --stat` le signalait : 256 lignes supprimées, quand je n'attendais que des ajouts.
- **Appris :**
  - Un message d'API qui répète des données déjà présentes dans d'autres champs impose une présentation : un client qui connaît le nom du soignant ne peut pas le substituer au code sans analyser la phrase.
  - Un test à part pour le message, plutôt qu'une assertion de plus dans le test de la règle : son nom documente le format, et c'est ce format qui changeait.
  - En Python, des parenthèses sans virgule autour d'une chaîne ne changent rien : elles servent à couper une ligne trop longue, et `ruff format` ne les retire pas. Une chaîne sans variable n'a pas à être une f-string, ruff le signale (règle F541).
  - pytest abrège les chaînes longues dans un message d'échec ; `-vv` les affiche en entier.
  - `new Map(liste.map((x) => [clé, valeur]))` construit un dictionnaire, comme `array_column($liste, 'valeur', 'clé')` en PHP. `Map.get` renvoie `undefined` pour une clé absente, et React n'affiche rien à sa place.
  - `??` ne remplace que `null` et `undefined`, comme en PHP ; `||` remplacerait aussi une chaîne vide, et masquerait un nom vide en base.
  - En JSX, les espaces en fin de ligne disparaissent ; `{" "}` garde l'espace quand Prettier coupe une ligne.
  - `getByText` compare le texte propre d'un élément, sans celui de ses enfants ; `toHaveTextContent` lit tout le texte, enfants compris, et accepte une partie de ce texte.
  - Une vérification d'absence passe aussi quand on cherche mal ; une vérification de présence échoue. Je préfère maintenant la seconde.
  - Avant de commiter un fichier copié, `git diff --stat` dit s'il ressemble à ce qu'on attend : un journal complété ne perd aucune ligne.
  - glab : `glab auth login` connecte la CLI au compte GitLab ; `glab mr list` liste les merge requests. Sans trousseau dans WSL, glab range son jeton en clair dans `~/.config/glab-cli/config.yml`, que je protège avec `chmod 600`.

### Tests

- `test_daily_rest_violation_message_gives_the_rest_and_the_minimum` : premier test de message de `test_rules.py`. A fait changer le message du repos quotidien et, dans le même commit, l'attente de `test_daily_rest_violation_is_returned_as_json` et de `test_stored_violations_of_the_period_are_returned`, qui comparent le JSON complet.
- `test_consecutive_nights_violation_message_gives_the_maximum` : a fait changer le message des nuits consécutives.
- `test_weekly_hours_violation_message_gives_the_total_and_the_maximum` : cinq postes de 12 heures, soit 60 heures pour un maximum de 48 ; a fait changer le message des heures hebdomadaires.
- `test_day_off_request_violation_message_mentions_the_request` : a fait changer le message des desiderata, qui ne cite plus la date, déjà dans `day`. Ce message devient une chaîne simple.
- Remaniement, parenthèses retirées autour de deux messages : aucun test modifié.
- `App › ignores the late answer of a week that is no longer shown`, renforcé : l'infraction tardive est complète, et le test vérifie que « Aucune infraction cette semaine. » reste affiché. Avec l'ancienne infraction, réduite à son message, le rendu aurait planté sans le drapeau, et le test aurait échoué pour une mauvaise raison. Vert dès le premier lancement ; vérifié en retirant le drapeau `ignore` du `.then` : il échoue.
- `ViolationList › names the staff member and the day of each violation` : rouge sur le texte. A fait naître la prop `staff`, la `Map` des noms et le jour mis en forme par `formatDayHeader`. Dans le même commit, les trois tests existants reçoivent la liste des soignants : le premier attend les lignes complètes, et le troisième compte les `listitem`, puisque `getAllByText` ne trouve plus le message. `App` transmet `schedule.staff`.
- `ViolationList › falls back to the code of an unknown staff member` : rouge, la ligne commençait par « , mar. 03/11 ». A fait naître le repli `?? violation.staff_id`.
- Données de test de `WeekGrid` au nouveau format : aucune assertion modifiée.

## 2026-11-30 · Étape 4 ter : explication des infractions par l'IA

Dans cette étape, l'IA a deux rôles : outil de développement, comme aux étapes précédentes, et brique du produit, avec Claude Haiku 5.5 qui explique les infractions. Ce journal parle du premier ; la section « Explication par l'IA » du README décrit le second.

- **Demandé à l'IA :** un bouton « Expliquer » à côté de chaque infraction, qui la fasse expliquer en français par un modèle d'Anthropic ; le cahier des charges de l'étape, puis un accompagnement test par test, avec une revue de chaque push. À partir du 3 décembre, pour le front puis pour les corrections du back, j'ai demandé les tests complets et le code seulement sous forme de pistes : j'écris le code, l'IA le vérifie sur sa propre implémentation. `CLAUDE.md` décrit maintenant cette façon de travailler.
- **Proposé :**
  - le principe : le moteur décide, le modèle explique. Le serveur recalcule les infractions de la période et ne fait expliquer que celle qu'il retrouve ; le message du moteur reste affiché dans tous les cas, et la page garde ce message au moindre problème ;
  - un module `explanations`, sans Django, qui construit le prompt, appelle l'API et contrôle la réponse : sortie JSON imposée par un schéma, réflexion du modèle coupée, plafond de 400 jetons, sept contrôles de la réponse, et une seule exception, `ExplanationError`, qui sort du module ;
  - ce qui part chez Anthropic : l'infraction, les seuils, les postes et les demandes de repos du soignant concerné, sans son code ni son nom ;
  - une variable propre au projet, `PLANNING_ANTHROPIC_API_KEY`, lue dans `backend/.env` par `uv run --env-file` : `ANTHROPIC_API_KEY` dans le terminal ferait passer la consommation de Claude Code sur le compte API ;
  - des tests sur une fausse API branchée sur le transport HTTP du vrai client du SDK (`httpx2.MockTransport`), l'équivalent du `MockHttpClient` de Symfony, et une fixture automatique qui vide la clé pour tous les tests ;
  - côté front, une union discriminée pour l'état de chaque ligne (`idle`, `loading`, `done`, `failed`), une fonction `postJson` à côté de `getJson`, et le contrôle de `response.ok` mis en commun dans `jsonOf` ;
  - un script personnel, `demarrer-docker`, hors du dépôt, quand PostgreSQL n'était pas démarré sur mon second poste : il signale un Docker Desktop arrêté sous Windows, puis lance `docker compose up -d --wait`.
- **Gardé / corrigé :**
  - Le paquet `explanations` est créé vide dans le commit de socle : ruff ne classe un import parmi ceux du projet que si le module existe, et le premier commit de test aurait échoué sur l'ordre des imports (I001) avant même pytest. J'avais d'abord oublié de pousser les deux fichiers vides ; je l'ai vu en relisant mes push.
  - J'ai demandé pourquoi `len(texts) != 1` n'avait pas de test. Aucun test ne le couvrait : `test_response_with_two_texts_is_rejected` est arrivé après le code, vérifié en remplaçant la condition par `if not texts:`. Depuis, la règle « chaque condition du code a un test qui échoue sans elle » est écrite dans `CLAUDE.md`, et deux tests paramétrés ont rejoint l'étape.
  - J'ai demandé pourquoi les tests de l'endpoint recevaient un paramètre `short_rest` jamais utilisé : la fixture sert pour ce qu'elle met en base, pas pour sa valeur. Elle passe par `@pytest.mark.usefixtures("short_rest")`.
  - J'ai ajouté un `CLAUDE.md` et un `.claude/settings.json` pour encadrer Claude Code dans ce dépôt : il ne commite ni ne pousse, ne lit pas `.env`, et demande confirmation avant un commit, un push ou une fusion. J'ai ensuite écrit la règle sous la forme `**/.env` et je l'ai étendue à l'écriture. Deux affirmations de l'IA sur ces règles étaient fausses :
    - elle m'a d'abord dit qu'une règle `Read` en refus ne bloquait pas `cat` dans Bash. La documentation de Claude Code dit le contraire : la règle couvre les commandes de fichier qu'il reconnaît (`cat`, `head`, `tail`, `sed`, `tee`) et les redirections, mais pas un script qui ouvre le fichier lui-même, ni une commande qui lit les fichiers sans les nommer, comme un `grep -r` lancé dans le dossier qui contient le fichier. Le bac à sable de Claude Code, qui bloquerait aussi ces cas, est reporté ;
    - elle m'a ensuite affirmé que `Read(.env)` ne visait que le `.env` de la racine du dépôt. C'était une supposition, et elle est fausse : d'après la même documentation, un nom de fichier seul suit la syntaxe de `.gitignore` et vaut à toute profondeur, si bien que `Read(.env)` et `Read(**/.env)` sont équivalents. Le motif `**/` ne change rien, sinon rendre l'intention visible.
  - Dans `jsonOf`, j'avais écrit `as Promise<T>` : ça compilait, parce que `response.json()` renvoie `any`, mais la conversion ne vérifiait rien. Corrigé en `as T`.
  - oxlint et `tsc` ont signalé un composant `ViolationItem` déclaré mais jamais utilisé, avant le push.
  - Une comparaison `==` au lieu de `===` est passée oxlint : la règle `eqeqeq` n'est pas active par défaut. Je l'ai corrigée, puis activée dans `.oxlintrc.json`.
  - J'ai demandé comment empêcher les tests d'utiliser ma clé. L'IA a montré qu'ils ne l'utilisaient pas : 108 tests lancés avec une fausse clé dans l'environnement et un garde qui refuse toute connexion hors de la machine, aucune tentative. Mais en simulant un test qui oublie la fausse API, elle a trouvé 10 tentatives de connexion vers Anthropic, et 4 tests sur 8 toujours verts, la vue rattrapant l'erreur réseau. La clé était celle des tests, donc sans coût. Une seconde fixture automatique, `no_real_anthropic_client`, fait maintenant échouer un tel test avec un message clair.
  - L'essai réel avec ma clé a fonctionné. Côté compte : des crédits prépayés sans recharge automatique, un workspace dédié avec une clé à durée courte, et deux anciennes clés de Claude Code révoquées après avoir vérifié avec `/status` que Claude Code passe par mon abonnement. L'IA a lu les pages de la Console dans le navigateur intégré, sans rien modifier.
  - Deux défauts relevés à la relecture de la branche, avant la fusion :
    - un vrai bug : deux infractions de repos le même jour pour le même soignant, après deux postes qui commencent ce jour-là. Le serveur prenait la première, et la seconde ligne recevait la mauvaise explication. La demande transmet maintenant aussi le message de l'infraction ;
    - l'interface : « Explication indisponible pour le moment » trompait quand le serveur n'a pas de clé, et rien ne permettait de réessayer après un échec. Le serveur dit maintenant pourquoi l'IA n'a rien donné (`reason`), et la page distingue trois cas, dont deux avec « Réessayer ».
  - L'IA proposait de noter dans les limites la perte du focus clavier quand le bouton disparaît. J'ai demandé pourquoi ne pas désactiver le bouton au lieu de le retirer. Retenu, avec une précision : `disabled` fait aussi perdre le focus, jsdom compris ; `aria-disabled` le garde. Le bouton n'est plus jamais retiré, et devient « Réessayer » quand une nouvelle demande a un sens.
  - J'ai ajouté `default: return state satisfies never;` au `switch` du contenu de la ligne. L'IA a vérifié que l'oubli d'un cas fait alors échouer `tsc`, alors que sans cette ligne la compilation passe et la ligne n'affiche rien.
  - J'avais gardé l'ancien test « says when no AI explanation is available » en ajoutant celui de l'IA non configurée, avec dans le code un texte de repli pour une réponse sans `reason`, que le serveur n'envoie plus. Vu en revue : test et repli retirés, et le repli remplacé par `return state.result.reason satisfies never;`, qui fait échouer `tsc` si une nouvelle raison apparaît sans son texte. En revue, l'IA a affirmé que ce repli était du code mort d'après les types. C'était faux à l'exécution : les types ne sont pas vérifiés quand la réponse arrive, et le test obsolète atteignait bien ce repli avec une réponse sans `reason`. Le retirer reste justifié, puisque le serveur envoie toujours `reason`, mais pour cette raison-là.
  - Trois fichiers copiés depuis Windows étaient marqués exécutables dans Git : `chmod -x`, et `install -m 644` pour les prochaines copies.
  - Un commit poussé avec le message du commit précédent, puis une coquille dans le message corrigé. Corrigés deux fois par `git rebase -i` (la seconde fois sans éditeur, avec `GIT_SEQUENCE_EDITOR`), puis poussés commit par commit pour garder un pipeline par commit.
- **Vérifié par :** ruff, `manage.py check`, `makemigrations --check`, pytest et `npm run check` en local et dans la CI ; un pipeline rouge pour chaque commit de test qui précède son code ; la réintroduction de l'erreur visée par chaque test vert dès son premier lancement ; chaque cycle vérifié par l'IA sur sa référence avant de me le donner, puis mon code rejoué sur cette référence, mutations comprises ; l'essai réel avec ma clé, sur les données de démonstration, dans la page et avec `curl` ; les réponses sans clé, 404 et 400 rejouées par l'IA sur ma branche ; l'absence d'appel réel dans les tests, contrôlée avec un garde qui refuse les connexions sortantes.
- **Bilan :** un module `explanations` et un endpoint côté back, un bouton et quatre états d'affichage côté front. 38 nouveaux tests : 29 côté back (20 dans `test_explanations.py`, pour 17 fonctions, et 9 dans `test_api_explanations.py`) et 9 côté front (8 dans `ViolationList.test.tsx`, 1 dans `App.test.tsx`). 153 tests en tout, 109 côté back et 44 côté front.
  - Ce qui a bien marché : la règle « une condition, un test qui échoue sans elle », née d'une de mes questions et appliquée ensuite à tout le back ; la référence de l'IA, sur laquelle chaque cycle a été vérifié avant de m'être donné ; les tests complets avec le code en pistes, qui m'ont fait écrire tout le code du front ; mes questions (le paramètre inutilisé, les tests et la clé, le focus) qui ont chacune changé le code.
  - Ce qui a moins bien marché : deux fichiers vides oubliés dans le socle ; un test obsolète gardé, avec un repli de code pour le faire passer ; deux messages de commit à réécrire ; une comparaison `==` que l'outil ne voyait pas encore ; trois affirmations fausses de l'IA, sur `cat` et sur la portée de `Read(.env)`, puis sur un code « mort » qu'un test exécutait, dont la seconde présentée comme un fait alors qu'elle n'était pas vérifiée.
- **Appris :**
  - Une sortie JSON imposée par un schéma garantit la forme, pas le contenu : une explication bien formée, sur la bonne règle, peut être fausse. La validation et le repli sur le message du moteur restent nécessaires.
  - Sur Haiku 5.5, la réflexion du modèle consomme les jetons de sortie : avec un plafond de 400, elle pourrait les épuiser avant la réponse. `thinking={"type": "disabled"}` la coupe.
  - Simuler l'API au niveau HTTP plutôt que remplacer `client.messages.create` teste aussi la requête construite par le SDK et sa conversion des erreurs en exceptions. `max_retries=0` évite les nouvelles tentatives du SDK, qui feraient traîner les tests d'erreur.
  - `monkeypatch.setattr(views, "anthropic_client", ...)` remplace la fonction là où la vue la cherche, comme on remplace un service dans le conteneur de test de Symfony. Une fixture `autouse` s'applique à tous les tests, et pytest l'installe avant les autres fixtures.
  - Une vue qui rattrape toutes les erreurs de l'API peut faire passer un test qui appelle réellement le réseau. Un test doit échouer bruyamment s'il sort de la machine.
  - En TypeScript, `response.json()` renvoie `any` : `as Promise<T>` compile sans rien prouver.
  - Une union discriminée sur `status` remplace plusieurs booléens. `satisfies never` dans le `default` d'un `switch` fait vérifier par le compilateur que tous les cas sont traités, comme un `match` PHP sans `default`, mais avant l'exécution.
  - `aria-disabled` garde le focus clavier, `disabled` le retire. Le clic n'est pas bloqué par `aria-disabled` : le gestionnaire doit l'ignorer lui-même.
  - Une zone `role="status"` n'est annoncée de façon fiable que si elle existe avant le changement de son contenu.
  - `mockResolvedValueOnce` et `mockImplementationOnce` enchaînés donnent une réponse différente à chaque appel, comme `willReturnOnConsecutiveCalls` dans PHPUnit. Une promesse dont on garde la fonction `resolve` permet de vérifier l'état intermédiaire, puis de libérer la réponse.
  - Dans une règle `Read` de Claude Code, un nom de fichier seul vaut à toute profondeur, comme dans un `.gitignore` : `Read(.env)` et `Read(**/.env)` sont équivalents. Une règle en refus bloque `cat`, `head` ou `sed` dans Bash, mais pas un script qui ouvre le fichier lui-même.
  - Une affirmation de l'IA sur un outil se vérifie dans sa documentation, citée mot pour mot, avant d'entrer dans le code ou dans ce journal.
  - `git rebase -i` corrige le message d'un commit déjà poussé sur ma branche. `GIT_SEQUENCE_EDITOR` remplace l'éditeur de la liste des commits, pour le faire sans éditeur. Pousser ensuite commit par commit garde un pipeline par commit.

### Tests

Côté back, `test_explanations.py`, sans base de données :

- `test_explanation_is_read_from_the_json_response` : a fait naître `explain_violation`, la fausse API et ses fixtures.
- `test_request_is_capped_by_max_tokens` : le modèle et le plafond demandés partent dans la requête.
- `test_request_disables_thinking_and_asks_for_json` : réflexion coupée, sortie JSON avec `rule` et `explanation` obligatoires.
- `test_prompt_contains_the_violation_and_the_schedule_of_its_staff_member` : l'infraction, les postes du soignant, le seuil et sa demande de repos ; vérifie aussi la consigne système. A fait naître `build_prompt`.
- `test_prompt_leaves_out_other_staff_members` : rouge, a fait naître les deux filtres ; vérifié en les retirant tour à tour.
- `test_truncated_response_is_rejected` : `stop_reason` à `max_tokens`, avec un JSON complet, pour que seul ce contrôle puisse la rejeter.
- `test_refusal_is_rejected` : vert dès le premier lancement ; vérifié en ne refusant que `max_tokens`.
- `test_response_without_text_is_rejected` et `test_response_with_two_texts_is_rejected` : un seul bloc de texte. Le second, ajouté après le code, est vérifié avec `if not texts:`.
- `test_response_that_is_not_json_is_rejected`.
- `test_response_without_explanation_is_rejected`, paramétré : `missing`, `not_text`, `not_an_object`.
- `test_explanation_of_another_rule_is_rejected`, paramétré : `other_rule`, `missing_rule`. Le second détecte `payload["rule"]` à la place de `payload.get("rule")`.
- `test_blank_explanation_is_rejected` : vérifié en retirant `strip()`.
- `test_explanation_above_maximum_length_is_rejected`, puis `test_explanation_at_maximum_length_is_accepted` : 600 caractères entourés d'espaces. Détecte `>=`, la longueur comptée avant le nettoyage, et l'explication renvoyée sans nettoyage.
- `test_api_error_is_raised_as_explanation_error` : réponse 529, `overloaded_error`.
- `test_network_error_is_raised_as_explanation_error` : vert dès le premier lancement ; vérifié avec `except anthropic.APIStatusError`, qui laisse passer les erreurs réseau.

Côté back, `test_api_explanations.py`, avec la base :

- `test_stored_violation_is_explained_by_the_ai` : a fait naître le serializer, la vue, la route et `anthropic_client`.
- `test_second_rest_violation_of_the_same_day_is_explained` : rouge, la consigne contenait le repos de 11 heures au lieu de celui de 2 heures. A fait ajouter le message à la recherche de l'infraction ; `REQUEST` reçoit le message dans le même commit.
- `test_unknown_violation_is_not_sent_to_the_ai` : 404, et aucune requête vers la fausse API.
- `test_engine_message_is_returned_when_the_ai_answer_is_rejected` : a fait naître le repli, puis `reason` à `ia_indisponible`.
- `test_engine_message_is_returned_without_api_key` : a fait naître le contrôle de la clé, puis `reason` à `non_configuree`.
- `test_explanation_request_requires_the_violation` : `staff_id`, `day`, `rule`, puis `message`, en erreur.
- `test_configured_model_and_token_cap_are_sent` : le modèle et le plafond des réglages, de bout en bout.
- `test_staff_member_is_not_identified_to_the_ai` : ni code ni nom dans le corps de la requête.
- `test_rejected_answer_is_logged` : « autre règle » dans le journal.
- Fixture `no_real_anthropic_client` : vérifiée en retirant la fausse API de la fixture `ai`. Cinq tests sur huit échouent avec « Client réel de l'API Anthropic : utiliser la fixture fake_anthropic. », et aucune connexion n'est tentée ; les trois autres ne vont jamais jusqu'au client.

Côté front, `ViolationList.test.tsx` :

- `ViolationList › lists the messages of the violations, in the given order` : adapté dans un commit à part, `toHaveLength(2)` puis `toHaveTextContent` ligne par ligne, le bouton s'ajoutant au texte de chaque ligne. Le tri ajouté par erreur reste détecté.
- `ViolationList › explains a violation with the AI on request` : l'explication, la mention, l'adresse, la méthode, l'en-tête et le corps de la requête, `message` compris depuis la correction du bug.
- `ViolationList › says when the AI explanation is not enabled on the server` : texte propre à `non_configuree`, bouton inactif.
- `ViolationList › lets the user retry when the AI gave no explanation` : « L'IA n'a pas donné d'explication. », puis « Réessayer » et un second appel qui réussit.
- `ViolationList › lets the user retry when the request fails with $failure`, paramétré : erreur réseau et statut 404. Né au cycle 3 pour l'échec de la requête, puis réécrit pour la nouvelle tentative ; vérifié en retirant le `catch`, puis en retirant `failed` des cas où l'on peut réessayer.
- `ViolationList › shows that the explanation is in progress until the answer arrives` : une réponse retenue, puis libérée. Vérifié en affichant « Explication en cours… » sans condition, une mutation que la version prévue au départ, avec une réponse qui n'arrivait jamais, laissait passer.
- `ViolationList › keeps the focused button, inactive, while the explanation loads and once shown` : rouge sur `toHaveFocus()`. Vérifié en retirant la garde du gestionnaire, en retirant `aria-disabled`, puis en le remplaçant par `disabled`.
- `ViolationList › announces the progress and the result in a status region shown from the start` : la zone existe, vide, avant le clic.
- Les autres tests de `ViolationList` reçoivent la semaine affichée, `{...WEEK}`, depuis le premier cycle.

Côté front, `App.test.tsx` :

- `App › asks the explanation of a violation for the displayed week` : vert dès le premier lancement ; vérifié en envoyant `days[0]` à la place de `days[6]` comme fin de période.

## 2026-12-04 · Versions 0.1.0 et 0.1.1 : fin du développement

- **Demandé à l'IA :** si le projet pouvait s'arrêter après l'étape 4 ter, puis une fermeture propre : dépendances à jour, `CLAUDE.md` et README de fin de projet, tag et release.
- **Proposé :**
  - arrêter le développement ici : le projet montre déjà le moteur, l'API, PostgreSQL, le front, l'appel à une API de LLM et les tests. Les scénarios Playwright, prévus en étape 5, deviennent une piste du README ;
  - Django 6.1.4 avant toute version : il corrige sept failles annoncées le 2 décembre 2026, dont une injection SQL de gravité haute dans les recherches `range` et `in` de l'ORM. Le code utilise `range`, sans passer par les alias ni les transformations concernés d'après l'annonce, mais on ne publie pas une version sur un Django connu pour une injection SQL. Le minimum passe à 6.1.4 dans `pyproject.toml` ;
  - les autres mises à jour : SDK anthropic 2.16, httpx2 2.17, ruff 0.17.6, et les dépendances du front. `npm audit` ne signale plus la faille de picomatch, et son piège sort de `CLAUDE.md` ;
  - le front en version 0.1.0, comme le back ; dans le README, le numéro de version, et « Suite » qui devient « Pistes » ;
  - toute la séquence rejouée par l'IA sur une copie de `main`, avec ma version d'uv (0.13.7), avant de me donner les commandes.
- **Gardé / corrigé :**
  - J'ai créé le tag `v0.1.0` et la release avant la fusion de la merge request !8. Le tag pointe donc sur la fusion de l'étape 4 ter, avec Django 6.1.3, et la MR !8 était encore ouverte. L'IA avait mis les commandes du tag dans le même message que celles de la merge request, sous le titre « Après la fusion », alors que la fusion attendait sa relecture et que sa commande n'y figurait pas : tout se prêtait à être enchaîné.
  - Le tag était déjà sur GitLab et, par le miroir, sur GitHub. La documentation de `git tag` (« On Re-tagging ») réserve le remplacement d'un tag au cas où il n'a encore été poussé nulle part, et je ne pousse jamais directement sur GitHub. J'ai donc gardé `v0.1.0` tel quel et publié une version corrective, `v0.1.1`, sur la fusion de la MR !8, avec une ligne dans la note de la 0.1.0 qui renvoie vers elle.
  - Le miroir a copié le tag, alors qu'il ne copie que les branches protégées. La documentation de GitLab ne dit rien des tags pour cette option ; un ticket GitLab signale ce comportement, et le tag est bien arrivé sur GitHub.
- **Vérifié par :** les pipelines de la MR !8 ; ruff, `manage.py check`, `makemigrations --check` et les 109 tests pytest ; `npm audit`, oxlint, Prettier, les 44 tests Vitest et le build ; la position des tags lue sur GitLab et sur GitHub (`git ls-remote`) ; la note publiée comparée à celle préparée.
- **Bilan du projet :** cinq étapes et deux étapes intermédiaires en un peu plus de trois semaines, du 12 novembre au 4 décembre 2026, chacune dans sa merge request. 153 tests écrits avant le code : 109 avec pytest, 44 avec Vitest. Ce journal tient, étape par étape, ce que l'IA a proposé, ce que j'ai gardé ou corrigé, et ses erreurs.
- **Appris :**
  - Un tag se pose sur le commit relu et fusionné : `git log -1` sur `main` juste avant `git tag`, et pas d'enchaînement de commandes qui attendent une relecture.
  - Un tag publié ne se déplace pas : Git ne met pas à jour les tags que les autres ont déjà récupérés. Une erreur de tag se corrige par une nouvelle version.
  - Une version corrective de Django annonce souvent des failles : lire l'annonce de sécurité avant de publier une version.
  - `glab release create` sur un tag qui a déjà sa release met à jour cette release, ses notes comprises.

## 2026-12-21 · Version 0.2.0 : couverture des tests et SonarQube Cloud

- **Demandé à l'IA :** reprendre le projet pour une version 0.2.0 (SonarQube Cloud, mypy, scénarios Playwright, Popover API), en commençant par SonarQube Cloud, et les fichiers de CI et de configuration de cette étape.
- **Proposé :**
  - des pipelines de merge request, avec un bloc `workflow` qui évite les pipelines en double : l'offre gratuite de SonarQube Cloud n'analyse que la branche principale et les merge requests ;
  - la couverture des tests : pytest-cov pour le back, branches comprises, et `@vitest/coverage-v8` pour le front, à la version exacte de Vitest. Les deux rapports passent des jobs de test au job d'analyse sous forme d'artefacts ;
  - `projectRoot: ".."` dans la configuration de Vitest, pour que `lcov.info` donne des chemins relatifs à la racine du dépôt (`frontend/src/…`), là où tourne le scanner ;
  - `sonar-project.properties` : les tests retirés des sources, les points d'entrée de Django et de Vite exclus de la couverture, et `sonar.qualitygate.wait=true` pour que le job échoue si le quality gate est rouge ;
  - la merge request créée au premier push par les options `-o` de `git push` : brouillon, assignée, branche supprimée à la fusion ;
  - toute la configuration rejouée par l'IA sur une copie de `main` avant de me donner les fichiers : 109 tests et 95 % de couverture pour le back, 44 tests et 97,8 % pour le front.
- **Gardé / corrigé :**
  - L'IA n'avait pas pu vérifier que le tag `12` de l'image du scanner existait, Docker Hub n'étant pas joignable depuis son espace de travail. Le runner a tiré l'image sans erreur.
  - Le premier job `sonarcloud` a échoué : « You are running CI analysis while Automatic Analysis is enabled ». L'analyse automatique était restée active sur le projet. Comme la documentation ne la propose que pour GitHub et Azure DevOps, l'IA a supposé un import depuis le miroir GitHub ; j'ai vérifié que le projet n'est relié qu'à GitLab. J'ai coupé l'analyse automatique dans Administration > Analysis Method et relancé le job : quality gate vert.
  - SonarQube for IDE ajouté aux extensions recommandées de VS Code, pour voir les remarques avant le push.
- **Vérifié par :** les pipelines de la MR !9, tous des pipelines de merge request, sans pipeline de branche en double ; le journal du job `backend` (109 tests, 95 %) ; mes lancements en local pour le front (44 tests, 97,8 %) ; les rapports de couverture téléchargés depuis GitLab et relus par l'IA ; le journal du scanner, où les deux rapports sont lus sans avertissement, puis `QUALITY GATE STATUS: PASSED`.
- **Appris :**
  - L'offre gratuite de SonarQube Cloud n'analyse que la branche principale et les merge requests : d'où les pipelines de merge request.
  - L'analyse d'une merge request ne porte que sur le code qu'elle change. Le bilan de tout le code vient de l'analyse de `main`.
  - Une variable CI/CD protégée ne sert qu'aux branches et aux tags protégés : `SONAR_TOKEN` est masquée, mais pas protégée, pour arriver dans les pipelines des merge requests.
  - Les chemins des rapports de couverture doivent être relatifs au dossier où tourne le scanner.

## 2026-12-21 · Version 0.2.0 : première analyse de main sur SonarQube Cloud

- **Demandé à l'IA :** relire la première analyse complète de `main`, après la fusion de la merge request !9.
- **Proposé :** l'IA a lu l'analyse par l'API publique de SonarQube Cloud, après que j'ai ajouté `sonarcloud.io` aux domaines qu'elle peut joindre. Quality gate vert, 0 bug, 0 code smell, 0 duplication, 0 security hotspot, 99,1 % de couverture. Trois lignes non couvertes : la création du vrai client Anthropic dans `api/views.py`, que les tests interdisent exprès, et deux lignes de `ViolationList.tsx`, à revoir à l'étape de la Popover API. Une vulnérabilité, `python:S2068`, qui faisait passer la note de sécurité à C : le mot de passe par défaut `planning` de la base locale, dans `settings.py`. Deux options : l'accepter avec la raison, ou retirer la valeur par défaut et fournir la variable à chaque lancement sur les deux postes, alors que le même mot de passe reste dans `compose.yaml` et `.gitlab-ci.yml`.
- **Gardé / corrigé :** j'ai accepté l'issue dans SonarQube Cloud, avec un commentaire qui renvoie au choix déjà documenté dans le README (« Choix et limites ») : valeur de développement pour une base locale qui n'écoute que sur 127.0.0.1.
- **Vérifié par :** l'API de SonarQube Cloud : issue « Accepted » avec son commentaire, plus aucune vulnérabilité ouverte, note de sécurité revenue à A.
- **Appris :** une issue acceptée reste visible, avec sa raison, mais ne compte plus dans les notes. Accepter n'est pas cacher : la décision et sa justification restent lisibles par qui consulte le projet.

## 2026-12-22 · Version 0.2.0 : mypy

- **Demandé à l'IA :** ajouter mypy au back et le lancer dans la CI.
- **Proposé :**
  - trois niveaux mesurés sur une copie de `main` : 2 erreurs avec la configuration par défaut, qui ne regarde pas le corps des fonctions sans annotations ; 162 en mode strict partout, dont 142 dans les tests ; 23 en mode strict sur l'application, avec le corps des tests vérifié sans annotations obligatoires. J'ai choisi ce dernier niveau ;
  - la configuration : plugins de django-stubs et de djangorestframework-stubs, `strict = true`, une exception pour `tests.*` (`explicit_package_bases`, puisque `tests/` n'a pas de `__init__.py`) ;
  - les types génériques des stubs : `QuerySet`, `ModelAdmin`, `ModelSerializer`, `ListAPIView`, et `Serializer[Any]` quand un serializer ne transforme pas un objet unique ;
  - `django-stubs-ext` et son `monkeypatch()`, parce que Django refuse `ModelAdmin[...]` à l'exécution ;
  - dans `validated_explanation`, l'explication rangée dans une variable testée par `isinstance`, pour que mypy sache que c'est du texte, sans changer les messages ;
  - des commits qui font baisser le nombre d'erreurs (23, 7, 4, 3, 0), et mypy ajouté à la CI seulement à zéro, pour garder chaque pipeline vert ;
  - toute l'étape rejouée par l'IA sur sa copie avant de me la donner : 0 erreur, 109 tests, 95 % de couverture.
- **Gardé / corrigé :**
  - J'ai typé les trois serializers qui construisent un objet du moteur avec cet objet (`Shift`, `DayOffRequest`, `RulesConfig`) plutôt qu'avec `Any`, et écrit `SlugRelatedField[StaffMember]` à l'appel. L'IA a testé les deux choix : ils fonctionnent.
  - mypy a trouvé deux fautes de ma part. Des guillemets autour de toute la classe de base (`"models.QuerySet"`) : Python recevait une chaîne au lieu d'une classe, et mypy plantait (INTERNAL ERROR), car son plugin Django importe les modèles. Puis `QuerySet["Shift"]` copié sur les demandes de repos : « Cannot resolve keyword 'day' », et un type de retour faux dans `views.py`. Les tests ne voyaient pas cette deuxième faute, puisque le nom entre crochets ne change rien à l'exécution.
  - L'IA s'est trompée deux fois de diagnostic : elle a attribué le message de Pylance à un environnement pas encore rechargé, puis le plantage de mypy à son cache. C'est la trace obtenue avec `--show-traceback` qui a montré les guillemets.
  - Le premier push a créé la merge request avant le commit 1, que j'avais fait par erreur sur mon `main` local. Je l'ai déplacé sur `ci/mypy` (`merge --ff-only`, puis `branch -f main origin/main`), sans rien toucher sur GitLab.
- **Vérifié par :** mypy à chaque commit, avec le nombre d'erreurs attendu ; les 109 tests et `manage.py check` ; les pipelines de merge request, verts à chaque push, puis avec mypy dans le job `backend` ; le quality gate de SonarQube Cloud sur la merge request !10.
- **Appris :**
  - Les stubs rendent génériques des classes de Django et de DRF : on précise entre crochets sur quel modèle elles portent.
  - Ce que mypy accepte, Python ne l'accepte pas toujours à l'exécution : `ModelAdmin[...]` demande `django-stubs-ext`.
  - `isinstance` sur une variable donne son type à mypy (narrowing). Sur une expression recalculée plus loin, il ne sert à rien.
  - Lire la trace complète d'une erreur avant de chercher une cause.
