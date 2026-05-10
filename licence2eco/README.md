# Licence 2 Économie — Université d'Antananarivo
## Plateforme de Ressources Pédagogiques

---

## Structure du projet

```
licence2eco/
├── app.py              ← Application Flask principale
├── database.py         ← Initialisation SQLite
├── data.db             ← Base de données (créée au 1er lancement)
├── requirements.txt    ← Dépendances Python
├── static/
│   ├── css/
│   │   └── main.css    ← Feuille de style (blanc/or/marine)
│   ├── js/
│   │   └── main.js     ← Scripts JS
│   └── uploads/        ← Fichiers uploadés par l'admin
└── templates/
    ├── base.html        ← Template de base
    ├── auth.html        ← Page connexion / inscription
    ├── home.html        ← Page d'accueil utilisateur
    └── admin/
        ├── base_admin.html  ← Template admin avec sidebar
        ├── dashboard.html   ← Tableau de bord
        ├── files.html       ← Gestion des dossiers
        └── users.html       ← Gestion des utilisateurs

```

---

## Installation et lancement

### 1. Prérequis
- Python 3.8 ou supérieur installé

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Lancer le site
```bash
python app.py
```

### 4. Ouvrir dans le navigateur
```
http://localhost:5000
```

---

## Accès

### Compte Admin
- **Identifiant :** `RAZAFILALAOMiranto`
- **Mot de passe :** `rinakely2004miranto2006`

### Étudiants
- S'inscrire via la page de connexion (onglet "Inscription")
- Les comptes sont sauvegardés dans `data.db` (SQLite)

---

## Fonctionnalités

### Étudiants
- Inscription avec identifiant, nom complet, date de naissance, mot de passe
- Connexion sécurisée (mots de passe hashés)
- Téléchargement des dossiers disponibles
- Recherche par nom, catégorie, description

### Admin
- Tableau de bord avec statistiques
- Upload de fichiers directement depuis l'ordinateur (PDF, ZIP, DOC, etc.)
- Suppression de dossiers (le fichier est supprimé du serveur)
- Consultation et suppression des comptes étudiants
- Voir les informations des inscrits (nom, date de naissance, date d'inscription)

---

## Notes techniques
- Base de données : SQLite (`data.db`) — persistante, pas de localStorage
- Mots de passe hashés avec Werkzeug (bcrypt-like)
- Upload max : 200 Mo par fichier
- Les fichiers uploadés sont stockés dans `static/uploads/`
