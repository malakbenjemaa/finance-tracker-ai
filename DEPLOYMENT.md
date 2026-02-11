# 🚀 Guide de Déploiement - Financial Budget Tracker V2

## 📋 Options de Déploiement

### 1. Streamlit Cloud (Gratuit & Recommandé)

#### Avantages
- ✅ Gratuit pour les projets publics
- ✅ Déploiement en un clic depuis GitHub
- ✅ HTTPS automatique
- ✅ Mise à jour automatique à chaque commit

#### Étapes

1. **Préparer le repository**
```bash
git init
git add .
git commit -m "Initial commit: Financial Budget Tracker V2"
git remote add origin <votre-repo-github>
git push -u origin main
```

2. **Déployer sur Streamlit Cloud**
- Aller sur [share.streamlit.io](https://share.streamlit.io)
- Connecter votre compte GitHub
- Sélectionner votre repository
- Spécifier : `app.py` comme main file
- Cliquer sur "Deploy"

3. **Configuration (optionnel)**
Créer `.streamlit/config.toml` :
```toml
[theme]
primaryColor = "#06D998"
backgroundColor = "#0C1026"
secondaryBackgroundColor = "#1B1F3E"
textColor = "#FFFFFF"
font = "sans serif"

[server]
maxUploadSize = 200
enableCORS = false
enableXsrfProtection = true
```

---

### 2. Heroku

#### Prérequis
```bash
pip install gunicorn
```

#### Fichiers nécessaires

**Procfile**
```
web: sh setup.sh && streamlit run app.py
```

**setup.sh**
```bash
mkdir -p ~/.streamlit/
echo "[server]
headless = true
port = $PORT
enableCORS = false
" > ~/.streamlit/config.toml
```

**runtime.txt**
```
python-3.11.0
```

#### Déploiement
```bash
heroku login
heroku create your-app-name
git push heroku main
heroku open
```

---

### 3. AWS EC2

#### Installation sur Ubuntu Server

```bash
# 1. Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# 2. Installer Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip -y

# 3. Cloner le projet
git clone <votre-repo>
cd finance-tracker-ai

# 4. Créer l'environnement virtuel
python3.11 -m venv venv
source venv/bin/activate

# 5. Installer les dépendances
pip install -r requirements.txt

# 6. Lancer l'application
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

#### Configuration Nginx (reverse proxy)

**/etc/nginx/sites-available/finance-tracker**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/finance-tracker /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### Service systemd (pour lancer au démarrage)

**/etc/systemd/system/finance-tracker.service**
```ini
[Unit]
Description=Financial Budget Tracker V2
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/finance-tracker-ai
Environment="PATH=/home/ubuntu/finance-tracker-ai/venv/bin"
ExecStart=/home/ubuntu/finance-tracker-ai/venv/bin/streamlit run app.py --server.port 8501

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable finance-tracker
sudo systemctl start finance-tracker
sudo systemctl status finance-tracker
```

---

### 4. Docker

#### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Installer les dépendances système
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copier les fichiers de requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code
COPY . .

# Exposer le port
EXPOSE 8501

# Healthcheck
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Lancer l'application
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### docker-compose.yml

```yaml
version: '3.8'

services:
  finance-tracker:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./Dataset.csv:/app/Dataset.csv
    environment:
      - STREAMLIT_SERVER_HEADLESS=true
      - STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
    restart: unless-stopped
```

#### Commandes Docker

```bash
# Build
docker build -t finance-tracker:v2 .

# Run
docker run -p 8501:8501 finance-tracker:v2

# Avec docker-compose
docker-compose up -d
```

---

### 5. Vercel (avec limitations)

⚠️ **Note**: Streamlit n'est pas officiellement supporté sur Vercel, mais possible avec workarounds.

Alternative : Utiliser **Streamlit Cloud** qui est optimisé pour Streamlit.

---

## 🔒 Sécurité

### 1. Variables d'environnement

Ne jamais commiter de secrets. Utiliser `.streamlit/secrets.toml` :

```toml
[database]
host = "your-db-host"
username = "your-username"
password = "your-password"

[api]
key = "your-api-key"
```

Accès dans le code :
```python
import streamlit as st
db_host = st.secrets["database"]["host"]
```

### 2. Protection par mot de passe

Ajouter dans `app.py` :
```python
import streamlit as st

def check_password():
    def password_entered():
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("Password incorrect")
        return False
    else:
        return True

if check_password():
    # Votre application ici
    pass
```

---

## 📊 Monitoring

### Google Analytics (optionnel)

Créer `.streamlit/config.toml` :
```toml
[browser]
gatherUsageStats = false

[server]
headless = true
```

Ajouter dans `app.py` :
```python
# Google Analytics
st.markdown("""
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_MEASUREMENT_ID');
</script>
""", unsafe_allow_html=True)
```

---

## 🔧 Optimisation des Performances

### 1. Caching

Le code utilise déjà `@st.cache_data` pour le chargement des données.

### 2. Réduction de la taille

```bash
# Installer uniquement les dépendances nécessaires
pip install --no-deps streamlit
```

### 3. Compression des assets

Pour les gros datasets, utiliser parquet au lieu de CSV :
```python
df.to_parquet('Dataset.parquet')
df = pd.read_parquet('Dataset.parquet')
```

---

## 📱 Mobile Responsive

L'application est déjà responsive grâce à Streamlit. Pour améliorer :

```python
# Détection mobile
import streamlit as st

def is_mobile():
    return st.session_state.get('is_mobile', False)

# Ajuster la mise en page
if is_mobile():
    st.set_page_config(layout="centered")
else:
    st.set_page_config(layout="wide")
```

---

## 🌐 Domaine Personnalisé

### Streamlit Cloud
1. Aller dans les settings de votre app
2. Ajouter votre domaine custom
3. Configurer le DNS (CNAME vers votre app.streamlit.app)

### Heroku
```bash
heroku domains:add www.your-domain.com
# Configurer DNS CNAME
```

---

## 📈 Scalabilité

Pour gérer plus d'utilisateurs :

1. **Streamlit Cloud** : Upgrade au plan Teams
2. **AWS** : Utiliser Load Balancer + Auto Scaling
3. **Docker** : Kubernetes avec replicas

---

## 🆘 Troubleshooting Déploiement

### Erreur: "ModuleNotFoundError"
```bash
pip freeze > requirements.txt
```

### Erreur: "Port already in use"
```bash
# Changer le port
streamlit run app.py --server.port 8502
```

### Erreur: "Memory limit exceeded"
- Réduire la taille du dataset
- Utiliser le caching agressif
- Upgrade le plan d'hébergement

---

## ✅ Checklist de Déploiement

- [ ] Tester localement avec `streamlit run app.py`
- [ ] Vérifier `requirements.txt` est à jour
- [ ] Ajouter `.gitignore` pour exclure `venv/`
- [ ] Créer `.streamlit/config.toml` pour la configuration
- [ ] Tester sur mobile (responsive)
- [ ] Configurer les secrets si nécessaire
- [ ] Activer HTTPS
- [ ] Configurer le monitoring
- [ ] Documenter l'URL de production dans README

---

**Bonne chance pour votre déploiement ! 🚀**
