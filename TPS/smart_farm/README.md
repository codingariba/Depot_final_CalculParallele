# Smart Farm – TP intégrateur : Serveur TCP IoT avec actionneurs

## Objectif

Ce TP constitue le projet intégrateur du module. Il reprend et étend les concepts des TP précédents (protocole NDJSON, validation, threading) pour construire un système IoT complet : un serveur TCP qui reçoit des lectures de capteurs agricoles, les valide, déclenche des actionneurs simulés (pompe, ventilateur), et log tout dans des fichiers structurés.

## Contenu

```
smart_farm/
├── src/
│   ├── main.py           # Vérifications rapides et assertions
│   ├── server.py         # Serveur TCP + actionneurs + logging dual (console + fichier)
│   ├── client.py         # Client TCP (envoi de lectures en flux continu)
│   ├── models.py         # SensorReading, IngestRequest, IngestResponse
│   ├── validation.py     # validate_single_reading(), validate_readings()
│   ├── protocol.py       # encode/decode NDJSON, build_message()
│   ├── etl_pipeline.py   # Pipeline de nettoyage et transformation des données
│   ├── actuators.py      # Logique de décision actionneur
│   └── utils.py          # Utilitaires divers
├── data/
│   └── rawdata.json      # Données de capteurs brutes
├── logs/
│   ├── server.log        # Log du serveur (toutes les connexions et actions)
│   ├── client.log        # Log des envois client
│   ├── server_logs.log   # Log résumé serveur
│   └── client_logs.log   # Log résumé client
└── outputs/
    ├── cleaned_data.csv       # Données nettoyées après ETL
    ├── cleaned_features.csv   # Features extraites
    ├── etl_logs.json/log      # Journal ETL
    └── quality_report.txt     # Rapport qualité des données
```

## Architecture

```
Client TCP (sensor_client) ──NDJSON TCP:9000──► Serveur TCP
                                                     │
                                              validate_readings()
                                                     │
                                        ┌────────────┴────────────┐
                                    accepted                   rejected
                                        │
                                  compute_actions()
                                   ├── humidity < 30 → turn_on_pump
                                   └── temp > 35 → turn_on_fan
                                        │
                                send_actions_to_actuator() ──TCP:9001──► Actionneur
                                        │
                                  IngestResponse → Client
```

## Modèle de donnée

```python
@dataclass
class SensorReading:
    request_id: str
    timestamp: str        # ISO8601
    sensor_id: str        # ex: "t01"
    site_id: str          # ex: "zone01"
    temperature: float    # °C, plage valide : -20 à 60
    humidity: float       # %, plage valide : 0 à 100
    irrigation: str       # "ON" | "OFF"
    battery: int = 100    # %, optionnel
```

## Règles de validation

| Champ         | Règle |
|--------------|-------|
| `sensor_id`  | Non vide |
| `site_id`    | Non vide |
| `temperature`| Entre -20 et 60 °C |
| `humidity`   | Entre 0 et 100 % |
| `irrigation` | `"ON"` ou `"OFF"` |

## Logique actionneur

| Condition                          | Action déclenchée   |
|-----------------------------------|---------------------|
| Humidité < 30% ET pompe à OFF     | `turn_on_pump`      |
| Température > 35°C                | `turn_on_fan`       |

## Protocole NDJSON

```json
{ "version": "v1", "type": "ingest_request", "request_id": "<uuid>", "sent_at": "<ISO>", "payload": { ... } }
```

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer le projet

### 1. Vérifications rapides

```bash
cd smart_farm
python src/main.py
```

### 2. Serveur TCP (port 9000)

```bash
python src/server.py --host 127.0.0.1 --port 9000
```

### 3. Client TCP

```bash
python src/client.py --host 127.0.0.1 --port 9000
```

### 4. Pipeline ETL

```bash
python src/etl_pipeline.py
# Résultats dans outputs/
```

## Vérifications (main.py)

Six assertions automatiques couvrent :
1. Encode/decode du protocole NDJSON
2. Lecture valide (aucune erreur)
3. Température aberrante détectée
4. `sensor_id` vide détecté
5. État irrigation testé
6. Structure protocolaire complète (`version`, `type`, `request_id`, `sent_at`)