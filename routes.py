
from flask import render_template, request, redirect, url_for, flash, jsonify
from models import Adherent, Livre, Auteur, Emprunt
from database import execute_query
from datetime import date


def get_library_statistics():
    """Source unique des indicateurs du tableau de bord et des statistiques."""
    row = (execute_query("""
        SELECT
          (SELECT COUNT(*) FROM livres) AS livres,
          (SELECT COUNT(*) FROM auteurs) AS auteurs,
          (SELECT COUNT(*) FROM adherents) AS adherents,
          (SELECT COUNT(*) FROM emprunts WHERE retourne = FALSE) AS en_cours,
          (SELECT COUNT(*) FROM emprunts WHERE retourne = TRUE) AS retournes,
          (SELECT COUNT(*) FROM emprunts WHERE retourne = FALSE) AS non_retournes,
          (SELECT COUNT(DISTINCT code_livre) FROM emprunts WHERE retourne = FALSE) AS empruntes,
          (SELECT COUNT(*) FROM emprunts
             WHERE retourne = FALSE AND date_retour_prevue < CURDATE()) AS retards,
          (SELECT COUNT(*) FROM livres l
             WHERE l.disponible = TRUE
               AND (SELECT COUNT(*) FROM emprunts e
                    WHERE e.code_livre = l.code_livre AND e.retourne = FALSE)
                   < l.nbre_exemplaires) AS disponibles
    """) or [{}])[0]
    keys = ('livres', 'auteurs', 'adherents', 'en_cours', 'retournes',
            'non_retournes', 'empruntes', 'retards', 'disponibles')
    return {key: int(row.get(key) or 0) for key in keys}

def init_routes(app):
    
    
    @app.route('/')
    def index():
        counters = get_library_statistics()
        recent_emprunts = execute_query("""
            SELECT e.*, a.nom_adh, a.prenom_adh, l.titre_livre
            FROM emprunts e
            JOIN adherents a ON e.code_adh = a.code_adh
            JOIN livres l ON e.code_livre = l.code_livre
            ORDER BY e.date_emprunt DESC, e.id_emprunt DESC
            LIMIT 5
        """) or []
        return render_template('index.html', counters=counters,
                               recent_emprunts=recent_emprunts, today=date.today())
 
    
    @app.route('/adherents')
    def adherents_list():
     
        adherents = Adherent.afficher_liste()
        return render_template('adherents/list.html', adherents=adherents)
    
    @app.route('/adherents/add', methods=['GET', 'POST'])
    def adherents_add():
       
        if request.method == 'POST':
            adherent = Adherent(
                nom_adh=request.form['nom_adh'],
                prenom_adh=request.form['prenom_adh'],
                nbr_emprunts_adh=0,
                classe=request.form.get('classe', '')
            )
            if adherent.ajouter():
                flash('Adhérent ajouté avec succès!', 'success')
                return redirect(url_for('adherents_list'))
            else:
                flash('Erreur lors de l\'ajout de l\'adhérent', 'error')
        return render_template('adherents/add.html')
    
    @app.route('/adherents/edit/<int:code_adh>', methods=['GET', 'POST'])
    def adherents_edit(code_adh):
       
        adherent_data = Adherent.get_by_id(code_adh)
        if not adherent_data:
            flash('Adhérent non trouvé', 'error')
            return redirect(url_for('adherents_list'))
        
        if request.method == 'POST':
            adherent = Adherent(
                code_adh=code_adh,
                nom_adh=request.form['nom_adh'],
                prenom_adh=request.form['prenom_adh'],
                nbr_emprunts_adh=int(request.form['nbr_emprunts_adh']),
                classe=request.form.get('classe', '')
            )
            if adherent.modifier():
                flash('Adhérent modifié avec succès!', 'success')
                return redirect(url_for('adherents_list'))
            else:
                flash('Erreur lors de la modification', 'error')
        
        return render_template('adherents/edit.html', adherent=adherent_data)
    
    @app.route('/adherents/delete/<int:code_adh>', methods=['POST'])
    def adherents_delete(code_adh):
        """Supprime un adhérent"""
        adherent = Adherent(code_adh=code_adh)
        if adherent.supprimer():
            flash('Adhérent supprimé avec succès!', 'success')
        else:
            flash('Erreur: Impossible de supprimer l\'adhérent (emprunts en cours ou erreur)', 'error')
        return redirect(url_for('adherents_list'))
    
   
    
    @app.route('/livres')
    def livres_list():
        """Affiche la liste des livres triés par ordre alphabétique"""
        livres = Livre.afficher_liste()
        return render_template('livres/list.html', livres=livres)
    
    @app.route('/livres/add', methods=['GET', 'POST'])
    def livres_add():
        """Ajoute un nouveau livre"""
        auteurs = Auteur.afficher_liste()
        if request.method == 'POST':
            livre = Livre(
                titre_livre=request.form['titre_livre'],
                nbre_page=int(request.form.get('nbre_page', 0)),
                code_auteur=int(request.form['code_auteur']) if request.form.get('code_auteur') else None,
                nbre_exemplaires=int(request.form.get('nbre_exemplaires', 1)),
                categorie=request.form.get('categorie', ''),
                disponible=request.form.get('disponible') == 'on'
            )
            if livre.ajouter():
                flash('Livre ajouté avec succès!', 'success')
                return redirect(url_for('livres_list'))
            else:
                flash('Erreur lors de l\'ajout du livre', 'error')
        return render_template('livres/add.html', auteurs=auteurs)
    
    @app.route('/livres/edit/<int:code_livre>', methods=['GET', 'POST'])
    def livres_edit(code_livre):
        """Modifie un livre existant"""
        livre_data = Livre.get_by_id(code_livre)
        if not livre_data:
            flash('Livre non trouvé', 'error')
            return redirect(url_for('livres_list'))
        
        auteurs = Auteur.afficher_liste()
        
        if request.method == 'POST':
            livre = Livre(
                code_livre=code_livre,
                titre_livre=request.form['titre_livre'],
                nbre_page=int(request.form.get('nbre_page', 0)),
                code_auteur=int(request.form['code_auteur']) if request.form.get('code_auteur') else None,
                nbre_exemplaires=int(request.form.get('nbre_exemplaires', 1)),
                categorie=request.form.get('categorie', ''),
                disponible=request.form.get('disponible') == 'on'
            )
            if livre.modifier():
                flash('Livre modifié avec succès!', 'success')
                return redirect(url_for('livres_list'))
            else:
                flash('Erreur lors de la modification', 'error')
        
        return render_template('livres/edit.html', livre=livre_data, auteurs=auteurs)
    
    @app.route('/livres/delete/<int:code_livre>', methods=['POST'])
    def livres_delete(code_livre):
        """Supprime un livre"""
        livre = Livre(code_livre=code_livre)
        if livre.supprimer():
            flash('Livre supprimé avec succès!', 'success')
        else:
            flash('Erreur: Impossible de supprimer le livre (emprunts en cours ou erreur)', 'error')
        return redirect(url_for('livres_list'))
    
 
    
    @app.route('/auteurs')
    def auteurs_list():
        """Affiche la liste des auteurs triés par ordre alphabétique"""
        auteurs = Auteur.afficher_liste()
        return render_template('auteurs/list.html', auteurs=auteurs)
    
    @app.route('/auteurs/add', methods=['GET', 'POST'])
    def auteurs_add():
        """Ajoute un nouvel auteur"""
        if request.method == 'POST':
            auteur = Auteur(
                nom_auteur=request.form['nom_auteur'],
                prenom_auteur=request.form['prenom_auteur']
            )
            if auteur.ajouter():
                flash('Auteur ajouté avec succès!', 'success')
                return redirect(url_for('auteurs_list'))
            else:
                flash('Erreur lors de l\'ajout de l\'auteur', 'error')
        return render_template('auteurs/add.html')
    
    @app.route('/auteurs/edit/<int:code_auteur>', methods=['GET', 'POST'])
    def auteurs_edit(code_auteur):
        """Modifie un auteur existant"""
        auteur_data = Auteur.get_by_id(code_auteur)
        if not auteur_data:
            flash('Auteur non trouvé', 'error')
            return redirect(url_for('auteurs_list'))
        
        if request.method == 'POST':
            auteur = Auteur(
                code_auteur=code_auteur,
                nom_auteur=request.form['nom_auteur'],
                prenom_auteur=request.form['prenom_auteur']
            )
            if auteur.modifier():
                flash('Auteur modifié avec succès!', 'success')
                return redirect(url_for('auteurs_list'))
            else:
                flash('Erreur lors de la modification', 'error')
        
        return render_template('auteurs/edit.html', auteur=auteur_data)
    
    @app.route('/auteurs/delete/<int:code_auteur>', methods=['POST'])
    def auteurs_delete(code_auteur):
        """Supprime un auteur"""
        auteur = Auteur(code_auteur=code_auteur)
        if auteur.supprimer():
            flash('Auteur supprimé avec succès!', 'success')
        else:
            flash('Erreur: Impossible de supprimer l\'auteur (livres associés ou erreur)', 'error')
        return redirect(url_for('auteurs_list'))
    
    
    @app.route('/emprunts')
    def emprunts_list():
        """Affiche la liste de tous les emprunts"""
        emprunts = Emprunt.lister_emprunts()
        return render_template('emprunts/list.html', emprunts=emprunts, today=date.today())
    
    @app.route('/emprunts/borrow', methods=['GET', 'POST'])
    def emprunts_borrow():
        """Emprunte un livre"""
        adherents = Adherent.afficher_liste()
        livres = Livre.afficher_liste()
        
        if request.method == 'POST':
            emprunt = Emprunt(
                code_adh=int(request.form['code_adh']),
                code_livre=int(request.form['code_livre']),
                date_emprunt=request.form['date_emprunt']
            )
            if emprunt.emprunter():
                flash('Livre emprunté avec succès!', 'success')
                return redirect(url_for('emprunts_list'))
            else:
                flash('Erreur: Livre non disponible ou erreur lors de l\'emprunt', 'error')
        
        return render_template('emprunts/borrow.html', adherents=adherents, livres=livres, today=date.today())
    
    @app.route('/emprunts/return', methods=['GET', 'POST'])
    def emprunts_return():
        """Retourne un livre emprunté"""
        emprunts_non_retournes = Emprunt.lister_non_retournes()
        
        if request.method == 'POST':
            emprunt = Emprunt(
                id_emprunt=int(request.form['id_emprunt']),
                date_retour_effective=request.form['date_retour_effective']
            )
            if emprunt.retourner():
                flash('Livre retourné avec succès!', 'success')
                return redirect(url_for('emprunts_list'))
            else:
                flash('Erreur lors du retour du livre', 'error')
        
        return render_template('emprunts/return.html', emprunts=emprunts_non_retournes, today=date.today())
    
    @app.route('/emprunts/borrowers/<int:code_livre>')
    def emprunts_borrowers(code_livre):

        livre = Livre.get_by_id(code_livre)
        emprunteurs = Emprunt.lister_emprunteurs_livre(code_livre)
        return render_template('emprunts/borrowers.html', livre=livre, emprunteurs=emprunteurs)
    
    @app.route('/emprunts/overdue')
    def emprunts_overdue():
        """Affiche la liste des retardataires"""
        retardataires = Emprunt.lister_retardataires()
        return render_template('emprunts/overdue.html', retardataires=retardataires)
    
    @app.route('/emprunts/unreturned')
    def emprunts_unreturned():
        """Affiche la liste des livres non retournés"""
        non_retournes = Emprunt.lister_non_retournes()
        return render_template('emprunts/unreturned.html', emprunts=non_retournes, today=date.today())

    
    @app.route('/statistiques')
    def statistiques():
        counters = get_library_statistics()
        query_livres = """
            SELECT l.titre_livre, COUNT(e.id_emprunt) as nb_emprunts
            FROM livres l
            JOIN emprunts e ON l.code_livre = e.code_livre
            GROUP BY l.code_livre, l.titre_livre
            HAVING COUNT(e.id_emprunt) > 0
            ORDER BY nb_emprunts DESC
            LIMIT 5
        """
        livres_plus_empruntes = execute_query(query_livres) or []
      
        query_classes = """
            SELECT COALESCE(NULLIF(TRIM(a.classe), ''), 'Non renseignée') AS classe,
                   COUNT(e.id_emprunt) AS nb_emprunts
            FROM emprunts e
            JOIN adherents a ON a.code_adh = e.code_adh
            GROUP BY COALESCE(NULLIF(TRIM(a.classe), ''), 'Non renseignée')
            ORDER BY nb_emprunts DESC
        """
        emprunts_par_classe = execute_query(query_classes) or []

        chart_data = {
            'livres': {
                'labels': [row['titre_livre'] for row in livres_plus_empruntes],
                'values': [int(row['nb_emprunts']) for row in livres_plus_empruntes]
            },
            'classes': {
                'labels': [row['classe'] for row in emprunts_par_classe],
                'values': [int(row['nb_emprunts']) for row in emprunts_par_classe]
            },
        }

        emprunts_par_mois = execute_query("""
            SELECT DATE_FORMAT(date_emprunt, '%Y-%m') AS mois,
                   COUNT(*) AS nb_emprunts
            FROM emprunts
            WHERE date_emprunt >= DATE_SUB(CURDATE(), INTERVAL 11 MONTH)
            GROUP BY DATE_FORMAT(date_emprunt, '%Y-%m')
            ORDER BY mois ASC
        """) or []

        chart_data['monthly'] = {
            'labels': [row['mois'] for row in emprunts_par_mois],
            'values': [int(row['nb_emprunts']) for row in emprunts_par_mois]
        }
        chart_data['availability'] = {
            'labels': ['Disponibles', 'Empruntés'],
            'values': [counters['disponibles'], counters['empruntes']]
        }
        chart_data['returns'] = {
            'labels': ['Retournés', 'Non retournés'],
            'values': [counters['retournes'], counters['non_retournes']]
        }

        repartition = [
            {'label': 'Retournés', 'valeur': counters['retournes']},
            {'label': 'En cours', 'valeur': counters['en_cours'] - counters['retards']},
            {'label': 'En retard', 'valeur': counters['retards']}
        ]
        
        return render_template('statistiques/index.html', 
                             counters=counters,
                             livres_plus_empruntes=livres_plus_empruntes,
                             emprunts_par_classe=emprunts_par_classe,
                             chart_data=chart_data,
                             emprunts_par_mois=emprunts_par_mois,
                             repartition=repartition)
    
    @app.route('/api/statistiques/livres')
    def api_statistiques_livres():
        """API pour les données des livres les plus empruntés"""
        query = """
            SELECT l.titre_livre, COUNT(e.id_emprunt) as nb_emprunts
            FROM livres l
            LEFT JOIN emprunts e ON l.code_livre = e.code_livre
            GROUP BY l.code_livre, l.titre_livre
            ORDER BY nb_emprunts DESC
            LIMIT 10
        """
        result = execute_query(query) or []
        return jsonify(result)
    
    @app.route('/api/statistiques/classes')
    def api_statistiques_classes():
        """API pour les données des emprunts par classe"""
        query = """
            SELECT COALESCE(NULLIF(TRIM(a.classe), ''), 'Non renseignée') AS classe,
                   COUNT(e.id_emprunt) AS nb_emprunts
            FROM emprunts e
            JOIN adherents a ON a.code_adh = e.code_adh
            GROUP BY COALESCE(NULLIF(TRIM(a.classe), ''), 'Non renseignée')
            ORDER BY nb_emprunts DESC
        """
        result = execute_query(query) or []
        return jsonify(result)
