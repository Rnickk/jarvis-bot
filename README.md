# 🤖 Bot Vinted — Nike & Under Armour Running

Ce bot surveille Vinted et t'envoie une alerte Telegram dès qu'une nouvelle annonce Nike Running ou Under Armour Running apparaît.

---

## ⚡ Installation rapide (5 minutes)

### Étape 1 — Créer ton bot Telegram

1. Ouvre Telegram et cherche **@BotFather**
2. Envoie `/newbot` et suis les instructions
3. Copie le **token** qu'il te donne (ex: `123456:ABCdef...`)

### Étape 2 — Récupérer ton Chat ID

1. Cherche **@userinfobot** sur Telegram
2. Envoie-lui n'importe quel message
3. Il te répond avec ton **Chat ID** (ex: `987654321`)

### Étape 3 — Déployer sur Render.com (gratuit)

1. Va sur [render.com](https://render.com) et crée un compte gratuit
2. Clique **New → Background Worker**
3. Connecte ton dépôt GitHub (ou upload les fichiers)
4. Dans **Environment Variables**, ajoute :
   - `TELEGRAM_TOKEN` → ton token BotFather
   - `TELEGRAM_CHAT_ID` → ton Chat ID
   - `CHECK_INTERVAL` → `300` (toutes les 5 minutes)
   - `MAX_PRICE` → ex: `80` pour filtrer sous 80€ (optionnel)
5. **Start Command** : `python bot.py`
6. Clique **Deploy** → c'est parti ! 🚀

---

## ⚙️ Variables d'environnement

| Variable         | Description                          | Défaut |
|------------------|--------------------------------------|--------|
| `TELEGRAM_TOKEN`  | Token de ton bot Telegram            | requis |
| `TELEGRAM_CHAT_ID`| Ton Chat ID Telegram                 | requis |
| `CHECK_INTERVAL`  | Secondes entre chaque vérification   | 300    |
| `MAX_PRICE`       | Prix maximum en € (filtre)           | 9999   |

---

## 🖥️ Lancer en local (optionnel)

```bash
# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables (Linux/Mac)
export TELEGRAM_TOKEN="ton_token"
export TELEGRAM_CHAT_ID="ton_chat_id"

# Lancer
python bot.py
```

---

## 🔧 Personnaliser les recherches

Dans `bot.py`, modifie la liste `SEARCH_QUERIES` :

```python
SEARCH_QUERIES = [
    {"label": "Nike Running", "query": "nike running"},
    {"label": "Under Armour Running", "query": "under armour running"},
    # Ajoute d'autres recherches ici !
    # {"label": "Adidas Running", "query": "adidas running"},
]
```

---

## ⚠️ Notes importantes

- Vinted n'a pas d'API officielle publique. Ce bot utilise l'API interne de Vinted, ce qui peut changer sans préavis.
- Respecte les CGU de Vinted : ce bot est à usage personnel uniquement.
- En cas de blocage, augmente `CHECK_INTERVAL` (ex: 600 secondes).
