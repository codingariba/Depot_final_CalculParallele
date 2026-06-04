# TP4 – Serveur RPC over HTTP (JSON-RPC style)

## Objectif

Implémenter un serveur HTTP multi-threadé exposant des méthodes distantes (style JSON-RPC) pour l'ingestion et les statistiques de données de capteurs IoT. Le serveur supporte les appels concurrents grâce à `ThreadingHTTPServer`.

## Contenu

```
TP4/
└── src/
    ├── server.py          # Serveur HTTP ThreadingHTTPServer + RPCHandler
    ├── router.py          # MethodRouter : registre des méthodes RPC
    ├── rpc_protocol.py    # Validation et construction des messages RPC
    ├── services.py        # Implémentations : health.ping, ingest.batch, stats.*
    ├── models.py          # SensorReading avec validation intégrée
    ├── test_scenario.py   # Script de test avec appels séquentiels
    └── test_batch.json    # Jeu de données de test
```

## Méthodes RPC disponibles

| Méthode                | Description |
|-----------------------|-------------|
| `health.ping`         | Vérifie que le serveur est actif |
| `ingest.batch`        | Ingère un lot de lectures capteur (max 1000) |
| `stats.daily_summary` | Calcule min/max/avg pour une date donnée |
| `stats.top_sensors`   | Classe les N capteurs par moyenne décroissante |

## Protocole de requête

```json
{
  "id": "<uuid>",
  "method": "ingest.batch",
  "params": {
    "readings": [
      { "sensor_id": "t01", "ts": "2026-03-24T10:00:00", "value": 22.5 }
    ]
  }
}
```

## Protocole de réponse

```json
{
  "id": "<uuid>",
  "result": { "accepted": 5, "rejected": 1, "errors": [] }
}
```

En cas d'erreur :
```json
{
  "id": "<uuid>",
  "error": { "code": -32602, "message": "Invalid params", "data": "..." }
}
```

## Codes d'erreur

| Code    | Signification |
|---------|--------------|
| -32700  | Corps HTTP vide |
| -32601  | Méthode inconnue |
| -32602  | Paramètres invalides |
| -32603  | Erreur interne serveur |
| 1002    | Payload trop grand (> 1000 lectures) |

## Concepts clés

- **`ThreadingHTTPServer`** – gestion concurrente des requêtes HTTP
- **`DataStore` thread-safe** – `threading.Lock` protège la liste partagée
- **MethodRouter** – registre découplé des méthodes RPC
- **Validation multicouche** – protocole + métier séparés
- **Filet de sécurité** – le serveur ne crashe jamais (except final + log)

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer le projet

### 1. Démarrer le serveur

```bash
cd TP4/src
python server.py
# Serveur RPC démarré sur http://127.0.0.1:8080
```

### 2. Lancer les tests

```bash
python test_scenario.py
```

### 3. Appel manuel (curl)

```bash
curl -X POST http://127.0.0.1:8080 \
  -H "Content-Type: application/json" \
  -d '{"id":"test","method":"health.ping","params":{}}'
```