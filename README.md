# 🔧 ALSTOM · XML Corrector

Application Streamlit de correction automatique des balises `PositionStatus` dans les fichiers XML contrats Pixid générés par l'ERP Alstom/Randstad.

## Problème corrigé

L'ERP génère incorrectement :
```xml
<PositionStatus>
    <Code>10 - Direct</Code>
    <Description/>
</PositionStatus>
```

L'app corrige automatiquement en :
```xml
<PositionStatus>
    <Code>10</Code>
    <Description>Direct</Description>
</PositionStatus>
```

## Fonctionnalités

- ✅ Upload XML → analyse automatique
- ✅ Visualisation avant/après (diff) avant validation
- ✅ Téléchargement du fichier corrigé (ISO-8859-1 préservé)
- ✅ Push automatique sur GitHub via API

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Configuration GitHub

1. Créer un **Personal Access Token** sur GitHub :
   - GitHub → Settings → Developer Settings → Personal Access Tokens → Tokens (classic)
   - Cocher la permission `repo`
   - Copier le token (`ghp_xxxx...`)

2. Dans l'app, renseigner dans le panneau latéral :
   - Token GitHub
   - Nom du repo (`username/alstom-xml`)
   - Branche (défaut : `main`)
   - Dossier de destination (défaut : `corriges`)

## Déploiement Streamlit Cloud

1. Pousser ce repo sur GitHub
2. Aller sur [share.streamlit.io](https://share.streamlit.io)
3. Connecter le repo → déployer `app.py`
4. Ajouter le token GitHub dans **Secrets** :
   ```toml
   # .streamlit/secrets.toml
   GITHUB_TOKEN = "ghp_xxxx"
   ```

## Structure du repo

```
alstom-xml-corrector/
├── app.py              # Application principale
├── requirements.txt    # Dépendances Python
├── README.md           # Ce fichier
└── corriges/           # Dossier créé automatiquement pour les XML corrigés
```
