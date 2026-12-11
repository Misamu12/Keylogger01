# Keylogger pynput et SQLite

Ce projet Python utilise `pynput` pour écouter les touches du clavier et
SQLite pour enregistrer les événements. Il peut également rejouer les touches
enregistrées.

> **Usage responsable** : utilisez ce programme uniquement sur votre propre
> ordinateur ou avec une autorisation explicite. Ne l'utilisez pas pour
> collecter sans consentement des mots de passe, messages ou données privées.

## Fonctionnalités

- Capture les caractères et les touches spéciales depuis le clavier.
- Enregistre chaque événement dans la table `keys`.
- Reconstruit les mots complets dans la table `words`.
- Retire le dernier caractère avec la touche Retour arrière.
- Termine un mot avec Espace, Entrée ou Tabulation.
- Arrête la capture avec la touche Échap.
- Joue de nouveau les touches stockées avec `replay()`.
- Permet de choisir un autre fichier SQLite que `keylog.db`.
- Affiche les mots reconstruits à la fin de la capture.

## Structure de la base de données

### Table `words`

| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER | Identifiant auto-incrémenté |
| `word` | TEXT | Mot terminé |
| `timestamp` | REAL | Horodatage Unix |

### Table `keys`

| Colonne | Type | Description |
|---|---|---|
| `id` | INTEGER | Identifiant auto-incrémenté |
| `key` | TEXT | Caractère ou nom de touche spéciale |
| `timestamp` | REAL | Horodatage Unix |

Exemples de valeurs : `a`, `b`, `space`, `enter`, `backspace`, `caps_lock`,
`esc` ou `unknown`.

## Prérequis

- Windows
- Python 3
- La bibliothèque `pynput`

## Installation

Depuis le dossier du projet :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install pynput
```

L'installation de `pynput` peut demander les autorisations nécessaires pour
la capture des touches sur Windows.

## Utilisation

### Capturer les touches

```powershell
.\.venv\Scripts\python.exe keylogger.py
```

Sans argument, le programme utilise `keylog.db`. Tapez du texte, puis appuyez
sur **Échap** pour arrêter. Les mots sont enregistrés lorsque vous appuyez sur
Espace, Entrée, Tabulation ou une autre touche non imprimable.

À la fin, le programme affiche les mots trouvés :

```text
bonjour le monde
```

### Utiliser une autre base

```powershell
.\.venv\Scripts\python.exe keylogger.py test.db
```

## Méthodes principales

### `init_db(path)`

Ouvre ou crée une base SQLite avec les tables `words` et `keys`.

Cette méthode :

1. ouvre la connexion SQLite ;
2. crée la table `words` si elle n'existe pas ;
3. crée la table `keys` si elle n'existe pas ;
4. valide les modifications ;
5. retourne la connexion.

### `serialize_key(key)`

Transforme une touche `pynput` en texte stockable dans SQLite.

- Une touche imprimable fournit généralement son caractère avec `key.char`.
- Une touche spéciale comme Espace fournit son nom avec `key.name`.
- Une valeur inconnue est enregistrée comme `unknown`.

Exemple :

```python
serialize_key(KeyCode.from_char("a"))  # "a"
serialize_key(Key.space)               # "space"
```

### `deserialize_key(value)`

Convertit une chaîne SQLite en objet accepté par `pynput`.

- Une chaîne d'un seul caractère devient un `KeyCode`.
- Une chaîne plus longue comme `space` est cherchée dans `Key`.

### `WordProcessor`

Transforme les événements clavier en mots.

Son comportement est :

- Échap : stoppe la capture en retournant `False`.
- Retour arrière : supprime le dernier caractère en cours.
- Espace, Entrée ou Tabulation : termine le mot courant.
- Caractère imprimable : ajoute le caractère au mot courant.
- Caractère non imprimable : termine le mot courant.

La méthode `flush()` enregistre le mot courant à partir du rappel `on_word`.

### `capture(db_path)`

Crée la base, écoute les touches et les stocke.

Pour chaque pression :

1. `serialize_key()` prépare la valeur ;
2. la touche est ajoutée dans `keys` ;
3. `WordProcessor.press()` met à jour le mot courant ;
4. les mots terminés sont ajoutés dans `words`.

La capture s'arrête dès que `WordProcessor.press()` retourne `False`.

### `replay(db_path)`

Lit les événements de la table `keys` dans leur ordre d'identifiant, puis les
rejoue avec `pynput.keyboard.Controller`.

Les caractères sont reconstitués avec `deserialize_key()`, puis pressés et
relâchés automatiquement.

Exemple depuis Python :

```python
import keylogger

keylogger.replay("keylog.db")
```

> Le clavier doit être placé dans l'application ou le champ de texte cible
> avant le lancement du rejeu.

### `main()`

Point d'entrée du script.

- prend le premier argument de la ligne de commande comme chemin SQLite ;
- utilise `keylog.db` par défaut ;
- lance `capture()` ;
- affiche les mots enregistrés.

## Vérifier les données

Afficher les mots enregistrés :

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('keylog.db'); print(c.execute('SELECT id, word, timestamp FROM words').fetchall()); c.close()"
```

Afficher toutes les touches enregistrées :

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('keylog.db'); print(c.execute('SELECT id, key, timestamp FROM keys').fetchall()); c.close()"
```

Lister les tables :

```powershell
.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('keylog.db'); print(c.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()); c.close()"
```

## Tester les fonctions sans capture globale

Cette vérification teste le traitement des mots et les conversions sans
lancer le listener du clavier :

```powershell
.\.venv\Scripts\python.exe -c "import keylogger; words=[]; p=keylogger.WordProcessor(words.append); p.press(keylogger.KeyCode.from_char('a')); p.press(keylogger.KeyCode.from_char('b')); p.press(keylogger.KeyCode.from_char('c')); p.press(keylogger.keyboard.Key.space); print(words)"
```

Résultat attendu :

```text
['abc']
```

## Dépannage

### `ModuleNotFoundError: No module named 'pynput'`

Vérifiez que vous utilisez l'interpréteur du dossier `.venv` :

```powershell
.\.venv\Scripts\python.exe -m pip install pynput
```

### `no such table: words`

La base n'a pas été initialisée. Lancez le script une fois avec Échap ou
appelez `init_db()` :

```powershell
.\.venv\Scripts\python.exe -c "import keylogger; c=keylogger.init_db('keylog.db'); c.close()"
```

### `database disk image is malformed`

La base SQLite est corrompue. Conservez une copie du fichier en cas de besoin,
puis créez une nouvelle base :

```powershell
Copy-Item keylog.db keylog.corrupt.db
Remove-Item keylog.db
.\.venv\Scripts\python.exe -c "import keylogger; c=keylogger.init_db('keylog.db'); c.close()"
```

Évitez `Remove-Item` tant qu'une tentative de récupération n'a pas été faite.
Une récupération peut être limitée si les pages SQLite sont gravement
endommagées.
