
from database import execute_query, execute_transaction
from datetime import datetime, timedelta

class Adherent:
  
    
    def __init__(self, code_adh=None, nom_adh="", prenom_adh="", nbr_emprunts_adh=0, classe=""):
        """
        Initialise un objet Adherent
        
        Args:
            code_adh (int): Code unique de l'adhérent
            nom_adh (str): Nom de l'adhérent
            prenom_adh (str): Prénom de l'adhérent
            nbr_emprunts_adh (int): Nombre d'emprunts actuels
            classe (str): Classe de l'adhérent
        """
        self.code_adh = code_adh
        self.nom_adh = nom_adh
        self.prenom_adh = prenom_adh
        self.nbr_emprunts_adh = nbr_emprunts_adh
        self.classe = classe
    
    def ajouter(self):
        """
        Ajoute un nouvel adhérent à la base de données
        
        Returns:
            bool: True si l'ajout a réussi, False sinon
        """
        query = """
            INSERT INTO adherents (nom_adh, prenom_adh, nbr_emprunts_adh, classe)
            VALUES (%s, %s, %s, %s)
        """
        result = execute_query(query, (self.nom_adh, self.prenom_adh, self.nbr_emprunts_adh, self.classe), fetch=False)
        return result is not None and result > 0
    
    def modifier(self):
        """
        Modifie les informations d'un adhérent existant
        
        Returns:
            bool: True si la modification a réussi, False sinon
        """
        query = """
            UPDATE adherents 
            SET nom_adh = %s, prenom_adh = %s, nbr_emprunts_adh = %s, classe = %s
            WHERE code_adh = %s
        """
        result = execute_query(query, (self.nom_adh, self.prenom_adh, self.nbr_emprunts_adh, self.classe, self.code_adh), fetch=False)
        return result is not None and result > 0
    
    def supprimer(self):
        """
        Supprime un adhérent de la base de données
        Vérifie d'abord s'il a des emprunts en cours
        
        Returns:
            bool: True si la suppression a réussi, False sinon
        """
        # Vérifier s'il y a des emprunts non retournés
        check_query = "SELECT COUNT(*) as count FROM emprunts WHERE code_adh = %s AND retourne = FALSE"
        check_result = execute_query(check_query, (self.code_adh,))
        
        if check_result and check_result[0]['count'] > 0:
            return False  # Ne peut pas supprimer un adhérent avec des emprunts en cours
        
        query = "DELETE FROM adherents WHERE code_adh = %s"
        result = execute_query(query, (self.code_adh,), fetch=False)
        return result is not None and result > 0
    
    @staticmethod
    def afficher_liste():
        """
        Récupère la liste de tous les adhérents triés par ordre alphabétique
        
        Returns:
            list: Liste des adhérents triés par nom puis prénom
        """
        query = """
            SELECT * FROM adherents 
            ORDER BY nom_adh ASC, prenom_adh ASC
        """
        return execute_query(query) or []
    
    @staticmethod
    def get_by_id(code_adh):
        """
        Récupère un adhérent par son code
        
        Args:
            code_adh (int): Code de l'adhérent
        
        Returns:
            dict: Données de l'adhérent ou None
        """
        query = "SELECT * FROM adherents WHERE code_adh = %s"
        result = execute_query(query, (code_adh,))
        return result[0] if result else None


class Auteur:
    """
    Classe représentant un auteur
    """
    
    def __init__(self, code_auteur=None, nom_auteur="", prenom_auteur=""):
        """
        Initialise un objet Auteur
        
        Args:
            code_auteur (int): Code unique de l'auteur
            nom_auteur (str): Nom de l'auteur
            prenom_auteur (str): Prénom de l'auteur
        """
        self.code_auteur = code_auteur
        self.nom_auteur = nom_auteur
        self.prenom_auteur = prenom_auteur
    
    def ajouter(self):
        """
        Ajoute un nouvel auteur à la base de données
        
        Returns:
            bool: True si l'ajout a réussi, False sinon
        """
        query = """
            INSERT INTO auteurs (nom_auteur, prenom_auteur)
            VALUES (%s, %s)
        """
        result = execute_query(query, (self.nom_auteur, self.prenom_auteur), fetch=False)
        return result is not None and result > 0
    
    def modifier(self):
        """
        Modifie les informations d'un auteur existant
        
        Returns:
            bool: True si la modification a réussi, False sinon
        """
        query = """
            UPDATE auteurs 
            SET nom_auteur = %s, prenom_auteur = %s
            WHERE code_auteur = %s
        """
        result = execute_query(query, (self.nom_auteur, self.prenom_auteur, self.code_auteur), fetch=False)
        return result is not None and result > 0
    
    def supprimer(self):
        """
        Supprime un auteur de la base de données
        Vérifie d'abord s'il a des livres associés
        
        Returns:
            bool: True si la suppression a réussi, False sinon
        """
        # Vérifier s'il y a des livres associés
        check_query = "SELECT COUNT(*) as count FROM livres WHERE code_auteur = %s"
        check_result = execute_query(check_query, (self.code_auteur,))
        
        if check_result and check_result[0]['count'] > 0:
            return False  # Ne peut pas supprimer un auteur avec des livres
        
        query = "DELETE FROM auteurs WHERE code_auteur = %s"
        result = execute_query(query, (self.code_auteur,), fetch=False)
        return result is not None and result > 0
    
    @staticmethod
    def afficher_liste():
        """
        Récupère la liste de tous les auteurs triés par ordre alphabétique
        
        Returns:
            list: Liste des auteurs triés par nom puis prénom
        """
        query = """
            SELECT * FROM auteurs 
            ORDER BY nom_auteur ASC, prenom_auteur ASC
        """
        return execute_query(query) or []
    
    @staticmethod
    def get_by_id(code_auteur):
        """
        Récupère un auteur par son code
        
        Args:
            code_auteur (int): Code de l'auteur
        
        Returns:
            dict: Données de l'auteur ou None
        """
        query = "SELECT * FROM auteurs WHERE code_auteur = %s"
        result = execute_query(query, (code_auteur,))
        return result[0] if result else None


class Livre:
    """
    Classe représentant un livre
    """
    
    def __init__(self, code_livre=None, titre_livre="", nbre_page=0, code_auteur=None, 
                 nbre_exemplaires=1, categorie="", disponible=True):
        """
        Initialise un objet Livre
        
        Args:
            code_livre (int): Code unique du livre
            titre_livre (str): Titre du livre
            nbre_page (int): Nombre de pages
            code_auteur (int): Code de l'auteur
            nbre_exemplaires (int): Nombre d'exemplaires disponibles
            categorie (str): Catégorie du livre
            disponible (bool): Si le livre est disponible
        """
        self.code_livre = code_livre
        self.titre_livre = titre_livre
        self.nbre_page = nbre_page
        self.code_auteur = code_auteur
        self.nbre_exemplaires = nbre_exemplaires
        self.categorie = categorie
        self.disponible = disponible
    
    def ajouter(self):
        """
        Ajoute un nouveau livre à la base de données
        
        Returns:
            bool: True si l'ajout a réussi, False sinon
        """
        query = """
            INSERT INTO livres (titre_livre, nbre_page, code_auteur, nbre_exemplaires, categorie, disponible)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        result = execute_query(query, (self.titre_livre, self.nbre_page, self.code_auteur, 
                                      self.nbre_exemplaires, self.categorie, self.disponible), fetch=False)
        return result is not None and result > 0
    
    def modifier(self):
        """
        Modifie les informations d'un livre existant
        
        Returns:
            bool: True si la modification a réussi, False sinon
        """
        query = """
            UPDATE livres 
            SET titre_livre = %s, nbre_page = %s, code_auteur = %s, 
                nbre_exemplaires = %s, categorie = %s, disponible = %s
            WHERE code_livre = %s
        """
        result = execute_query(query, (self.titre_livre, self.nbre_page, self.code_auteur,
                                      self.nbre_exemplaires, self.categorie, self.disponible, self.code_livre), fetch=False)
        return result is not None and result > 0
    
    def supprimer(self):
        """
        Supprime un livre de la base de données
        Vérifie d'abord s'il a des emprunts en cours
        
        Returns:
            bool: True si la suppression a réussi, False sinon
        """
        # Vérifier s'il y a des emprunts non retournés
        check_query = "SELECT COUNT(*) as count FROM emprunts WHERE code_livre = %s AND retourne = FALSE"
        check_result = execute_query(check_query, (self.code_livre,))
        
        if check_result and check_result[0]['count'] > 0:
            return False  # Ne peut pas supprimer un livre avec des emprunts en cours
        
        query = "DELETE FROM livres WHERE code_livre = %s"
        result = execute_query(query, (self.code_livre,), fetch=False)
        return result is not None and result > 0
    
    @staticmethod
    def afficher_liste():
        """
        Récupère la liste de tous les livres triés par ordre alphabétique (titre)
        
        Returns:
            list: Liste des livres triés par titre
        """
        query = """
            SELECT l.*, a.nom_auteur, a.prenom_auteur 
            FROM livres l
            LEFT JOIN auteurs a ON l.code_auteur = a.code_auteur
            ORDER BY l.titre_livre ASC
        """
        return execute_query(query) or []
    
    @staticmethod
    def get_by_id(code_livre):
        """
        Récupère un livre par son code
        
        Args:
            code_livre (int): Code du livre
        
        Returns:
            dict: Données du livre ou None
        """
        query = """
            SELECT l.*, a.nom_auteur, a.prenom_auteur 
            FROM livres l
            LEFT JOIN auteurs a ON l.code_auteur = a.code_auteur
            WHERE l.code_livre = %s
        """
        result = execute_query(query, (code_livre,))
        return result[0] if result else None
    
    def verifier_disponibilite(self):
        """
        Vérifie si le livre est disponible pour emprunt
        Compte les exemplaires disponibles (non empruntés)
        
        Returns:
            bool: True si disponible, False sinon
        """
        # Compter les emprunts non retournés pour ce livre
        query = """
            SELECT COUNT(*) as count 
            FROM emprunts 
            WHERE code_livre = %s AND retourne = FALSE
        """
        result = execute_query(query, (self.code_livre,))
        emprunts_en_cours = result[0]['count'] if result else 0
        
        # Le livre est disponible s'il reste des exemplaires
        return self.disponible and emprunts_en_cours < self.nbre_exemplaires


class Emprunt:
    """
    Classe représentant un emprunt de livre
    """
    
    def __init__(self, id_emprunt=None, code_adh=None, code_livre=None, 
                 date_emprunt=None, date_retour_prevue=None, 
                 date_retour_effective=None, retourne=False):
        """
        Initialise un objet Emprunt
        
        Args:
            id_emprunt (int): Identifiant unique de l'emprunt
            code_adh (int): Code de l'adhérent
            code_livre (int): Code du livre
            date_emprunt (date): Date de l'emprunt
            date_retour_prevue (date): Date de retour prévue (date_emprunt + 15 jours)
            date_retour_effective (date): Date de retour effective
            retourne (bool): Si le livre a été retourné
        """
        self.id_emprunt = id_emprunt
        self.code_adh = code_adh
        self.code_livre = code_livre
        self.date_emprunt = date_emprunt
        self.date_retour_prevue = date_retour_prevue
        self.date_retour_effective = date_retour_effective
        self.retourne = retourne
    
    def emprunter_legacy(self):
        """
        Enregistre un nouvel emprunt
        Calcule automatiquement la date de retour prévue (15 jours)
        Met à jour le compteur d'emprunts de l'adhérent
        
        Returns:
            bool: True si l'emprunt a réussi, False sinon
        """
        # Vérifier la disponibilité du livre
        livre = Livre.get_by_id(self.code_livre)
        if not livre:
            return False
        
        # Filtrer le dictionnaire pour ne garder que les clés valides du constructeur Livre
        valid_keys = ['code_livre', 'titre_livre', 'nbre_page', 'code_auteur', 
                     'nbre_exemplaires', 'categorie', 'disponible']
        livre_filtered = {k: livre[k] for k in valid_keys if k in livre}
        livre_obj = Livre(**livre_filtered)
        if not livre_obj.verifier_disponibilite():
            return False
        
        # Calculer la date de retour prévue (15 jours)
        if isinstance(self.date_emprunt, str):
            date_emprunt = datetime.strptime(self.date_emprunt, '%Y-%m-%d').date()
        else:
            date_emprunt = self.date_emprunt or datetime.now().date()
        
        date_retour_prevue = date_emprunt + timedelta(days=15)
        
        # Insérer l'emprunt
        query = """
            INSERT INTO emprunts (code_adh, code_livre, date_emprunt, date_retour_prevue, retourne)
            VALUES (%s, %s, %s, %s, %s)
        """
        result = execute_query(query, (self.code_adh, self.code_livre, date_emprunt, 
                                      date_retour_prevue, False), fetch=False)
        
        if result and result > 0:
            # Mettre à jour le compteur d'emprunts de l'adhérent
            update_query = """
                UPDATE adherents 
                SET nbr_emprunts_adh = nbr_emprunts_adh + 1
                WHERE code_adh = %s
            """
            execute_query(update_query, (self.code_adh,), fetch=False)
            return True
        
        return False
    
    def retourner_legacy(self):
        """
        Enregistre le retour d'un livre emprunté
        Met à jour le compteur d'emprunts de l'adhérent
        
        Returns:
            bool: True si le retour a réussi, False sinon
        """
        if isinstance(self.date_retour_effective, str):
            date_retour = datetime.strptime(self.date_retour_effective, '%Y-%m-%d').date()
        else:
            date_retour = self.date_retour_effective or datetime.now().date()
        
        query = """
            UPDATE emprunts 
            SET date_retour_effective = %s, retourne = TRUE
            WHERE id_emprunt = %s AND retourne = FALSE
        """
        result = execute_query(query, (date_retour, self.id_emprunt), fetch=False)
        
        if result and result > 0:
            # Récupérer le code_adh pour mettre à jour le compteur
            emprunt_query = "SELECT code_adh FROM emprunts WHERE id_emprunt = %s"
            emprunt_data = execute_query(emprunt_query, (self.id_emprunt,))
            
            if emprunt_data:
                # Mettre à jour le compteur d'emprunts de l'adhérent
                update_query = """
                    UPDATE adherents 
                    SET nbr_emprunts_adh = GREATEST(0, nbr_emprunts_adh - 1)
                    WHERE code_adh = %s
                """
                execute_query(update_query, (emprunt_data[0]['code_adh'],), fetch=False)
            return True
        
        return False
    
    def emprunter(self):
        livre = Livre.get_by_id(self.code_livre)
        if not livre:
            return False
        valid_keys = ['code_livre', 'titre_livre', 'nbre_page', 'code_auteur',
                      'nbre_exemplaires', 'categorie', 'disponible']
        if not Livre(**{k: livre[k] for k in valid_keys if k in livre}).verifier_disponibilite():
            return False
        date_emprunt = (datetime.strptime(self.date_emprunt, '%Y-%m-%d').date()
                        if isinstance(self.date_emprunt, str)
                        else self.date_emprunt or datetime.now().date())
        result = execute_transaction([
            ("""INSERT INTO emprunts
                (code_adh, code_livre, date_emprunt, date_retour_prevue, retourne)
                VALUES (%s, %s, %s, %s, FALSE)""",
             (self.code_adh, self.code_livre, date_emprunt,
              date_emprunt + timedelta(days=15))),
            ("""UPDATE adherents SET nbr_emprunts_adh = nbr_emprunts_adh + 1
                WHERE code_adh = %s""", (self.code_adh,))
        ])
        return bool(result and result[0] > 0 and result[1] > 0)

    def retourner(self):
        date_retour = (datetime.strptime(self.date_retour_effective, '%Y-%m-%d').date()
                       if isinstance(self.date_retour_effective, str)
                       else self.date_retour_effective or datetime.now().date())
        result = execute_transaction([
            ("""UPDATE adherents a JOIN emprunts e ON e.code_adh = a.code_adh
                SET a.nbr_emprunts_adh = GREATEST(0, a.nbr_emprunts_adh - 1)
                WHERE e.id_emprunt = %s AND e.retourne = FALSE""", (self.id_emprunt,)),
            ("""UPDATE emprunts SET date_retour_effective = %s, retourne = TRUE
                WHERE id_emprunt = %s AND retourne = FALSE""",
             (date_retour, self.id_emprunt))
        ])
        return bool(result and result[0] > 0 and result[1] > 0)

    @staticmethod
    def lister_emprunts():
        """
        Récupère la liste de tous les emprunts
        
        Returns:
            list: Liste de tous les emprunts avec détails
        """
        query = """
            SELECT e.*, 
                   a.nom_adh, a.prenom_adh,
                   l.titre_livre
            FROM emprunts e
            JOIN adherents a ON e.code_adh = a.code_adh
            JOIN livres l ON e.code_livre = l.code_livre
            ORDER BY e.date_emprunt DESC
        """
        return execute_query(query) or []
    
    @staticmethod
    def lister_retardataires():
        """
        Récupère la liste des emprunteurs en retard
        
        Returns:
            list: Liste des emprunts non retournés et en retard
        """
        query = """
            SELECT e.*, 
                   a.nom_adh, a.prenom_adh,
                   l.titre_livre,
                   DATEDIFF(CURDATE(), e.date_retour_prevue) as jours_retard
            FROM emprunts e
            JOIN adherents a ON e.code_adh = a.code_adh
            JOIN livres l ON e.code_livre = l.code_livre
            WHERE e.retourne = FALSE 
            AND e.date_retour_prevue < CURDATE()
            ORDER BY e.date_retour_prevue ASC
        """
        return execute_query(query) or []
    
    @staticmethod
    def lister_non_retournes():
        """
        Récupère la liste de tous les livres non retournés
        
        Returns:
            list: Liste des emprunts non retournés
        """
        query = """
            SELECT e.*, 
                   a.nom_adh, a.prenom_adh,
                   l.titre_livre
            FROM emprunts e
            JOIN adherents a ON e.code_adh = a.code_adh
            JOIN livres l ON e.code_livre = l.code_livre
            WHERE e.retourne = FALSE
            ORDER BY e.date_retour_prevue ASC
        """
        return execute_query(query) or []
    
    @staticmethod
    def lister_emprunteurs_livre(code_livre):
        """
        Récupère la liste des emprunteurs d'un livre spécifique
        
        Args:
            code_livre (int): Code du livre
        
        Returns:
            list: Liste des emprunteurs du livre
        """
        query = """
            SELECT e.*, 
                   a.nom_adh, a.prenom_adh
            FROM emprunts e
            JOIN adherents a ON e.code_adh = a.code_adh
            WHERE e.code_livre = %s
            ORDER BY e.date_emprunt DESC
        """
        return execute_query(query, (code_livre,)) or []
