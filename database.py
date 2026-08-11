import logging
import os

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', '3306')),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'bibliotheque_db'),
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci'
}

MYSQL_HELP = ("Impossible de se connecter à MySQL. Vérifiez que MySQL est "
              "démarré dans XAMPP et écoute sur le port 3306.")


def get_connection(include_database=True):
    config = DB_CONFIG.copy()
    if not include_database:
        config.pop('database', None)
    try:
        connection = mysql.connector.connect(**config)
        return connection if connection.is_connected() else None
    except Error as exc:
        logger.error("Connexion MySQL impossible: %s", exc)
        print(MYSQL_HELP)
        return None


def execute_query(query, params=None, fetch=True):
    connection = get_connection()
    if not connection:
        return None
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        if fetch:
            return cursor.fetchall()
        connection.commit()
        return cursor.rowcount
    except Error as exc:
        logger.error("Erreur SQL: %s", exc)
        connection.rollback()
        return None
    finally:
        if cursor:
            cursor.close()
        if connection.is_connected():
            connection.close()


def execute_transaction(statements):
    """Exécute plusieurs écritures dans une transaction atomique."""
    connection = get_connection()
    if not connection:
        return None
    cursor = None
    try:
        cursor = connection.cursor()
        rowcounts = []
        for query, params in statements:
            cursor.execute(query, params or ())
            rowcounts.append(cursor.rowcount)
        connection.commit()
        return rowcounts
    except Error as exc:
        logger.error("Transaction MySQL annulée: %s", exc)
        connection.rollback()
        return None
    finally:
        if cursor:
            cursor.close()
        if connection.is_connected():
            connection.close()


SCHEMA_QUERIES = [
    """CREATE TABLE IF NOT EXISTS auteurs (
      code_auteur INT AUTO_INCREMENT PRIMARY KEY, nom_auteur VARCHAR(100) NOT NULL,
      prenom_auteur VARCHAR(100) NOT NULL, INDEX idx_nom (nom_auteur)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
    """CREATE TABLE IF NOT EXISTS adherents (
      code_adh INT AUTO_INCREMENT PRIMARY KEY, nom_adh VARCHAR(100) NOT NULL,
      prenom_adh VARCHAR(100) NOT NULL, nbr_emprunts_adh INT DEFAULT 0,
      classe VARCHAR(50), INDEX idx_nom (nom_adh)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
    """CREATE TABLE IF NOT EXISTS livres (
      code_livre INT AUTO_INCREMENT PRIMARY KEY, titre_livre VARCHAR(200) NOT NULL,
      nbre_page INT, code_auteur INT, nbre_exemplaires INT DEFAULT 1,
      categorie VARCHAR(100), disponible BOOLEAN DEFAULT TRUE,
      FOREIGN KEY (code_auteur) REFERENCES auteurs(code_auteur) ON DELETE SET NULL,
      INDEX idx_titre (titre_livre), INDEX idx_categorie (categorie)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci""",
    """CREATE TABLE IF NOT EXISTS emprunts (
      id_emprunt INT AUTO_INCREMENT PRIMARY KEY, code_adh INT NOT NULL,
      code_livre INT NOT NULL, date_emprunt DATE NOT NULL,
      date_retour_prevue DATE NOT NULL, date_retour_effective DATE NULL,
      retourne BOOLEAN DEFAULT FALSE,
      FOREIGN KEY (code_adh) REFERENCES adherents(code_adh) ON DELETE CASCADE,
      FOREIGN KEY (code_livre) REFERENCES livres(code_livre) ON DELETE CASCADE,
      INDEX idx_date_retour (date_retour_prevue), INDEX idx_retourne (retourne)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"""
]


def init_db():
    """Crée uniquement la base et les tables absentes, sans toucher aux données."""
    connection = get_connection(include_database=False)
    if not connection:
        return False
    cursor = None
    try:
        cursor = connection.cursor()
        database_name = DB_CONFIG['database'].replace('`', '')
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        connection.commit()
    except Error as exc:
        logger.error("Initialisation de la base impossible: %s", exc)
        print(MYSQL_HELP)
        return False
    finally:
        if cursor:
            cursor.close()
        if connection.is_connected():
            connection.close()

    for query in SCHEMA_QUERIES:
        if execute_query(query, fetch=False) is None:
            return False

    # Migration additive pour les anciennes installations, sans perte de données.
    column = execute_query("""
        SELECT COUNT(*) AS total
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'adherents'
          AND COLUMN_NAME = 'classe'
    """, (DB_CONFIG['database'],))
    if column and column[0]['total'] == 0:
        if execute_query(
            "ALTER TABLE adherents ADD COLUMN classe VARCHAR(50) NULL AFTER nbr_emprunts_adh",
            fetch=False
        ) is None:
            return False
    return True
