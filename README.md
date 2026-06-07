# 🐍 LogiTrack Hub (Python Engine)

Version asynchrone haute performance du moteur logistique multi-protocole LogiTrack, propulsée par **FastAPI**, **Pydantic v2** et l'Event Loop native de Python (**`asyncio`**).

---

## 🗺️ Cartographie des Protocoles (Python Stack)

L'état applicatif est partagé au sein d'un dictionnaire synchrone (`dict`), protégé des corruptions mémoires par la nature mono-threadée (sur le code CPU) de l'Event Loop asynchrone de Python.

| Protocole | Composant / Bibliothèque | Point d'entrée | Format |
| :--- | :--- | :--- | :--- |
| **REST API** | `FastAPI` + `Pydantic` | `http://localhost:3000/api/v1` | JSON |
| **WebSockets** | `FastAPI (ASGI)` + ConnectionManager | `ws://localhost:3000/ws` | JSON (Frames) |
| **Webhooks** | `httpx` + `asyncio.create_task` | Sortant (`X-LogiTrack-Signature`) | JSON + HMAC-SHA256 |
| **gRPC** | `grpclib` + `betterproto` | `127.0.0.1:50051` | Protobuf (Binaire) |
| **Message Queue** | `saq` (Async Redis Queue) | Connexion Redis (`:6379`) | JSON (Tâches de fond) |
| **SOAP (WSDL)** | `xml.etree.ElementTree` | `http://localhost:3000/soap` | XML |

---

## 🚀 Démarrage Rapide

### Prérequis
* **Python 3.10+**
* Un serveur **Redis** local actif sur le port `6379`

### Installation & Lancement
```bash
# 1. Créer et activer l'environnement virtuel
python -m venv .venv
source .venv/bin/activate  # Mac/Linux
# ou .venv\Scripts\activate sur Windows

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer l'application globale (REST, WebSockets, gRPC, MQ Worker, SOAP)
python app/main.py
```
### Documentation Interactive Auto-générée
Une fois le serveur démarré, l'interface Swagger UI interactive est accessible à l'adresse :
👉 http://localhost:3000/docs
### Exécution des tests
```bash
pytest -v
```
## 🛠️ Compilation Protobuf (gRPC)
Si vous modifiez le fichier .proto, régénérez le code Python via :
```bash
protoc -I proto --python_betterproto_out=app/server/generated proto/tracking.proto
```
---
# 🗺️ Roadmap LogiTrack Python — Objectif V1 Production
## 🏗️ Étape 1 : Passage à l'Échelle (Scaling & Concurrence)
- **Déploiement Multi-Processus (Uvicorn Workers)** : L'Event Loop de Python étant mono-threadée, elle ne profite que d'un seul cœur CPU. En production, on configure Uvicorn (ou Gunicorn) pour lancer plusieurs workers parallèles (généralement $2 \times \text{nb\_coeurs} + 1$).
- **Externalisation du State (Redis Shared Memory)** : > ⚠️ Attention au piège : Si on lance 4 workers Uvicorn, on aura 4 dictionnaires dict isolés en mémoire. Le chauffeur qui tape le Worker 1 ne sera pas visible sur le gRPC du Worker 2.Il est donc indispensable de remplacer notre dictionnaire app_state.drivers par un stockage partagé dans Redis (via redis.asyncio), pour que tous les processus partagent le même état en temps réel.
## ⚡ Étape 2 : Boost des Performances CPU
- **Sérialisation Orjson** : Le parsing des JSON dans FastAPI via le module standard json peut vite devenir un goulet d'étranglement CPU sous haute charge. On remplace le décodeur par orjson, une bibliothèque ultra-rapide écrite en Rust pour Python.
- **Boucle d'Événements Uvloop** : Remplacer la boucle asyncio par défaut par uvloop. C'est un drop-in replacement écrit en Cython qui double la vitesse de traitement des sockets de FastAPI, rapprochant ses performances I/O de celles de Node.js/Go.
## 🔐 Étape 3 : Observabilité & Robustesse
- **Gestion du Graceful Shutdown** : Configurer les écoutes de signaux (SIGTERM) dans le hook lifespan pour s'assurer que le Worker MQ finit son job en cours et que le serveur gRPC ferme ses connexions proprement avant que Kubernetes ou Docker ne tue le conteneur.
- **Logs Structurés avec Loguru & OpenTelemetry** : Bannir les print au profit de structures JSON standardisées et asynchrones pour envoyer les traces directement dans un collecteur (Grafana Loki, Datadog).
