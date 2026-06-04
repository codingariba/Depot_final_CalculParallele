# TP2 – Serveur TCP d'ingestion IoT

## Objectif

Mettre en place un serveur TCP qui reçoit des mesures de capteurs IoT, les valide et renvoie un rapport d'ingestion structuré. Le protocole de communication utilise NDJSON (Newline-Delimited JSON) sur TCP.

## Contenu

```
TP2/
├── main_demo.py              # Script de démo (client en mode flux continu)
├── data/
│   └── sample_readings.json  # Jeu de données de test
├── src/
│   ├── client.py             # Client TCP (flux continu)
│   ├── server.py             # Serveur TCP d'ingestion
│   ├── models.py             # Dataclasses : SensorReading, IngestRequest/Response
│   ├── protocol.py           # Encode/decode NDJSON
│   └── validators.py         # Règles de validation métier
```

## Protocole

Les messages sont échangés au format NDJSON (un objet JSON par ligne) avec la structure :

```json
{
  "version": "v1",
  "type": "ingest_request",
  "request_id": "<uuid>",
  "sent_at": "<ISO8601>",
  "payload": { ... }
}
```

Types supportés : `ingest_request` → `ingest_response` / `error`

## Concepts clés

- **TCP socket** – `socket.AF_INET`, `SOCK_STREAM`, `bind/listen/accept`
- **NDJSON** – protocole léger basé sur des lignes JSON délimitées par `\n`
- **Validation métier** – vérification des plages de valeurs, champs obligatoires
- **Dataclasses** – contrats de messages typés (`SensorReading`, `IngestRequest`)
- **Timeout client** – protection contre les connexions qui ne répondent pas

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer le projet

### 1. Démarrer le serveur

```bash
cd TP2
python -m src.server --host 127.0.0.1 --port 9000
```

### 2. Lancer le client (flux continu toutes les 5s)

```bash
python -m src.client --host 127.0.0.1 --port 9000 --data data/sample_readings.json
```

### 3. Démo rapide

```bash
python main_demo.py
```

## Format des données d'entrée (`sample_readings.json`)

```json
[
  {
    "sensor_id": "t01",
    "type": "temperature",
    "value": 22.5,
    "unit": "°C",
    "timestamp": "2026-02-24T14:00:00"
  }
]
```

## Réponse du serveur

```json
{
  "accepted_count": 8,
  "rejected_count": 2,
  "errors": [
    { "sensor_id": "h03", "field": "value", "message": "Valeur hors plage [0-100]" }
  ],
  "processing_time_ms": 1.23
}
```