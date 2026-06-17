# Symptom Checker — Bilingual Medical NLP

Application de vérification de symptômes bilingue (FR/EN) avec pipeline NLP local,
reconnaissance d'entités médicales, détection de négation (NegEx), qualificateurs
d'intensité et intégration d'un LLM local (Llama 3.2 1B).

## Architecture

```
Frontend (React/Vite) :3000
        │
Backend (Express/Node) :4000
        │
NLP Service (FastAPI/Python) :8000
        │
        ├── CamemBERT NER (FR)         — Jean-Baptiste/camembert-ner
        ├── Biomedical NER (EN)        — d4data/biomedical-ner-all
        ├── NegEx (négation clinique)  — local (negex.py)
        ├── Intensity detector         — local (intensity.py)
        ├── SNOMED engine              — local (engine.py + snomed_local DB)
        └── Llama 3.2 1B (llama-cpp)  — extraction symptômes colloquiaux
        │
PostgreSQL :5432  (base symptom_checker, table snomed_local — 142 concepts)
```

---

## Prérequis système

| Outil | Version minimale |
|---|---|
| Ubuntu | 22.04+ |
| Python | 3.10+ |
| Node.js | 18+ |
| PostgreSQL | 14+ |
| RAM | 8 GB (16 GB recommandés) |
| Disque | 8 GB libres |

---

## Installation complète

### 1. Cloner le projet

```bash
git clone https://github.com/<ton-compte>/symptom-checker.git
cd symptom-checker
```

### 2. PostgreSQL

```bash
# Installer PostgreSQL si nécessaire
sudo apt install postgresql postgresql-contrib -y
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Créer la base et l'utilisateur
sudo -u postgres psql <<EOF
CREATE DATABASE symptom_checker;
ALTER USER postgres WITH PASSWORD 'TON_MOT_DE_PASSE';
\c symptom_checker
CREATE EXTENSION IF NOT EXISTS pg_trgm;
EOF

# Appliquer les migrations
sudo -u postgres psql -d symptom_checker -f database/migrations/001_init.sql
sudo -u postgres psql -d symptom_checker -f database/migrations/002_snomed.sql

# Charger les concepts SNOMED locaux (142 concepts FR+EN)
sudo -u postgres psql -d symptom_checker -f database/seeds/snomed_concepts.sql
```

### 3. Backend Node.js

```bash
cd backend
npm install

# Créer le fichier d'environnement
cat > .env <<EOF
PORT=4000
PGHOST=localhost
PGPORT=5432
PGDATABASE=symptom_checker
PGUSER=postgres
PGPASSWORD=TON_MOT_DE_PASSE
NLP_SERVICE_URL=http://localhost:8000
EOF

cd ..
```

### 4. Frontend React

```bash
cd frontend
npm install
cd ..
```

### 5. Python — Service NLP

```bash
# Installer pip si absent
python3 -m ensurepip --upgrade 2>/dev/null || \
  wget -qO- https://bootstrap.pypa.io/get-pip.py | python3

# Installer les dépendances Python
pip install --break-system-packages \
  fastapi "uvicorn[standard]" pydantic \
  "transformers>=4.44.0" sentencepiece \
  "torch>=2.3.0" --index-url https://download.pytorch.org/whl/cpu \
  langdetect psycopg2-binary protobuf tiktoken

# Créer le fichier d'environnement NLP
cat > nlp-service/.env <<EOF
PGHOST=localhost
PGPORT=5432
PGDATABASE=symptom_checker
PGUSER=postgres
PGPASSWORD=TON_MOT_DE_PASSE
EOF
```

### 6. Modèles HuggingFace (NER)

Téléchargement automatique au premier démarrage du service NLP.
Les deux modèles utilisés :

| Modèle | Usage | Taille |
|---|---|---|
| `Jean-Baptiste/camembert-ner` | NER français | ~420 MB |
| `d4data/biomedical-ner-all` | NER médical anglais | ~255 MB |

Pour les pré-télécharger manuellement :

```bash
python3 -c "
from transformers import pipeline
pipeline('ner', model='Jean-Baptiste/camembert-ner', aggregation_strategy='simple')
pipeline('ner', model='d4data/biomedical-ner-all', aggregation_strategy='simple')
print('Modèles téléchargés.')
"
```

### 7. LLM local — Llama 3.2 1B (optionnel mais recommandé)

Le LLM améliore la compréhension des expressions colloquiales et des phrases complexes.

#### Option A — Via Ollama (recommandé)

```bash
# Télécharger et installer Ollama
curl -fsSL https://ollama.com/install.sh | sh
# ou si curl absent :
wget -qO- https://ollama.com/install.sh | sh

# Démarrer le serveur Ollama
ollama serve &

# Télécharger le modèle Llama 3.2 1B (~1.3 GB)
ollama pull llama3.2:1b
```

Le modèle sera stocké dans `~/.ollama/models/blobs/`.
Chemin du blob à noter pour la variable `LLM_MODEL_PATH` ci-dessous.

#### Option B — llama-cpp-python (si Ollama non disponible)

```bash
# Installer llama-cpp-python (wheel pré-compilé CPU)
pip install llama-cpp-python \
  --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu \
  --break-system-packages

# Télécharger un modèle GGUF Llama 3.2 1B depuis HuggingFace
# Ex : https://huggingface.co/bartowski/Llama-3.2-1B-Instruct-GGUF
# Placer le fichier .gguf dans : nlp-service/models/llama3.2-1b.gguf
```

Puis configurer dans `nlp-service/.env` :

```bash
LLM_MODEL_PATH=/chemin/vers/llama3.2-1b.gguf
LLM_THREADS=4
```

> Sans LLM, le service fonctionne en mode dégradé : NER + NegEx + SNOMED restent actifs,
> seule l'extraction de symptômes colloquiaux est désactivée.

---

## Démarrage des services

Ouvrir 3 terminaux (ou utiliser tmux/screen) :

```bash
# Terminal 1 — Service NLP (FastAPI)
PGPASSWORD=TON_MOT_DE_PASSE \
PYTHONPATH=/chemin/vers/symptom-checker/nlp-service \
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 \
  --app-dir nlp-service

# Terminal 2 — Backend (Express)
cd backend && node src/index.js

# Terminal 3 — Frontend (React/Vite)
cd frontend && npm run dev
```

Accès : **http://localhost:3000**

---

## Variables d'environnement

### `backend/.env`

```env
PORT=4000
PGHOST=localhost
PGPORT=5432
PGDATABASE=symptom_checker
PGUSER=postgres
PGPASSWORD=<mot_de_passe_postgres>
NLP_SERVICE_URL=http://localhost:8000
```

### `nlp-service/.env`

```env
PGHOST=localhost
PGPORT=5432
PGDATABASE=symptom_checker
PGUSER=postgres
PGPASSWORD=<mot_de_passe_postgres>
LLM_MODEL_PATH=/home/<user>/.ollama/models/blobs/<sha256-...>
LLM_THREADS=4
```

---

## Pipeline NLP — Fonctionnement

```
Texte patient (FR ou EN)
    │
    ├─► [LLM Llama 3.2 1B]  Extraction JSON {present, absent}
    │        └─► filtré par SYMPTOM_MAP (anti-hallucination)
    │
    ├─► [CamemBERT / BioNER] Entités nommées médicales
    │
    ├─► [NegEx]  Détection de négation clinique
    │        ex: "sans toux" → toux=absent
    │            "pas de fièvre" → fièvre=absent
    │            virgule = reset de portée
    │
    ├─► [Intensity]  Qualificateurs de sévérité
    │        ex: "légère fièvre" → poids 0.6
    │            "intense douleur" → poids 1.8
    │
    ├─► [SNOMED Engine]  Vote pondéré → top 4 diagnostics
    │        (142 concepts locaux FR+EN, pg_trgm fallback)
    │
    └─► [NL Summary]  Résumé clinique en langage naturel (FR/EN)
```

---

## Structure du projet

```
symptom-checker/
├── backend/
│   ├── src/
│   │   ├── index.js              # Express app
│   │   ├── routes/
│   │   │   ├── analyze.js        # POST /api/analyze
│   │   │   └── history.js        # GET  /api/history
│   │   └── services/
│   │       ├── nlpService.js     # Proxy → FastAPI :8000
│   │       └── consultationService.js
│   └── package.json
├── frontend/
│   └── src/                      # React + Vite + Tailwind CSS
├── nlp-service/
│   ├── main.py                   # FastAPI entrypoint
│   ├── ner.py                    # CamemBERT + BioNER
│   ├── engine.py                 # SNOMED voting engine
│   ├── negex.py                  # NegEx négation clinique
│   ├── intensity.py              # Qualificateurs d'intensité
│   ├── descriptions.py           # Textes cliniques FR/EN (45+ disorders)
│   ├── llm.py                    # Llama 3.2 1B — extraction symptômes
│   ├── snomed.py                 # Requêtes PostgreSQL pg_trgm
│   └── requirements.txt
├── database/
│   ├── migrations/
│   │   ├── 001_init.sql          # Tables consultations + sessions
│   │   └── 002_snomed.sql        # Table snomed_local + index pg_trgm
│   └── seeds/
│       └── snomed_concepts.sql   # 142 concepts SNOMED CT (FR+EN)
└── .gitignore
```

---

## Notes importantes

- **Modèles LLM** : non inclus dans le dépôt (trop volumineux). À télécharger séparément.
- **SNOMED CT** : utilise un sous-ensemble local de 142 concepts (symptômes + troubles courants). Pour un usage clinique complet, il faut une licence SNOMED International.
- **Pas de données patient** : aucune donnée personnelle n'est incluse dans le repo.
- **GPU** : non requis. Tout fonctionne en CPU (plus lent mais fonctionnel).

---

## Technologies

| Composant | Technologie |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS |
| Backend | Node.js, Express, Helmet, Morgan |
| NLP Service | Python, FastAPI, Uvicorn |
| NER Français | CamemBERT (`Jean-Baptiste/camembert-ner`) |
| NER Anglais | BioBERT (`d4data/biomedical-ner-all`) |
| LLM local | Llama 3.2 1B via llama-cpp-python |
| Négation | NegEx (implémentation custom FR/EN) |
| Base de données | PostgreSQL + extension `pg_trgm` |
| Terminologie | SNOMED CT (sous-ensemble local) |
