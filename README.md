# Bibliothèque — installation Windows avec XAMPP

Application Flask de gestion de bibliothèque utilisant MySQL. XAMPP fournit uniquement MySQL pour le développement local ; Apache n’est pas nécessaire pour exécuter Flask.

## Installation

1. Installez Python 3.8+ et XAMPP.
2. Dans **XAMPP Control Panel**, démarrez **MySQL** sur le port `3306`.
3. Ouvrez PowerShell dans le dossier du projet puis exécutez :

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

4. Ouvrez [http://localhost:5000](http://localhost:5000).

Au démarrage, l’application crée `bibliotheque_db` seulement si elle est absente, puis crée uniquement les tables manquantes. Elle ne supprime et ne réinitialise aucune donnée existante.

## Configuration MySQL

Les valeurs XAMPP par défaut sont `localhost`, port `3306`, utilisateur `root`, mot de passe vide et base `bibliotheque_db`.

Pour les modifier, copiez `.env.example` vers `.env` :

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=bibliotheque_db
FLASK_SECRET_KEY=une-cle-locale-secrete
```

Le fichier `.env` est ignoré par Git. Aucun identifiant MySQL n’est transmis au navigateur.

## Dépannage

Si MySQL est inaccessible, vérifiez dans XAMPP qu’il affiche **Running** et écoute sur `3306`. L’application affiche alors une explication claire et interrompt proprement son démarrage.

Si PowerShell refuse l’activation :

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\.venv\Scripts\Activate.ps1
```

## Fonctionnalités

- livres, auteurs et adhérents ;
- emprunts, retours, retards et non-retournés ;
- historique des emprunteurs ;
- tableau de bord et statistiques issus de MySQL ;
- interface responsive avec thèmes clair et sombre.
