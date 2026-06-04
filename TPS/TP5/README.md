# TP5 – Pipeline de traitement de flux avec DLQ et métriques

## Objectif

Construire un pipeline de traitement asynchrone multi-producteurs / multi-workers avec gestion des erreurs (dead-letter queue), métriques en temps réel et persistance CSV des données valides.

## Contenu

```
TP5/
├── src/
│   ├── main.py         # Orchestration : lance producteurs, workers, monitor
│   ├── messages.py     # EventMessage – contrat de message avec retry count
│   ├── producers.py    # burst_producer – envoie des bursts de messages
│   ├── workers.py      # worker_loop – traitement + retry + DLQ
│   ├── metrics.py      # PipelineMetrics thread-safe + monitor_loop
│   ├── storage.py      # CSVStorage – persistance et agrégation
│   ├── pipeline.py     # Pipeline – queue, DLQ, stop_event, threads
│   ├── broker.py       # Broker simple (version TP5)
│   ├── client1.py      # Client producteur 1
│   └── client2.py      # Client producteur 2
├── logs/
│   └── pipeline.log    # Log complet de l'exécution
└── outputs/
    ├── valid_readings.csv    # Lectures acceptées
    └── dead_letters.json     # Messages définitivement échoués
```

## Architecture du pipeline

```
Prod-1 ──┐
Prod-2 ──┼──► Queue(maxsize=50) ──► Worker-1 ──► CSVStorage
Prod-3 ──┘                      └──► Worker-2 ──► DLQ (si échec x3)
                                          ▲
                                    Monitor (toutes les 2s)
```

## Comportement

- **3 producteurs** envoient chacun 5 bursts de 30 messages
- **2 workers** traitent les messages avec possibilité de retry (max 3 tentatives)
- Les messages valides sont sauvegardés en CSV
- Les messages définitivement échoués vont en DLQ → `dead_letters.json`
- Le **monitor** affiche backlog, débit et latence toutes les 2 secondes

## Métriques collectées

| Métrique         | Description |
|------------------|-------------|
| `success`        | Messages traités avec succès |
| `failures`       | Messages envoyés en DLQ |
| `retries`        | Nombre total de retentatives |
| `rate_per_sec`   | Débit moyen (msg/s) |
| `avg_latency_ms` | Latence moyenne de traitement |

## Concepts clés

- **`queue.Queue` thread-safe** – communication producteurs/workers
- **`threading.Event`** – arrêt propre (`stop_event`)
- **Dead-letter queue (DLQ)** – isolation des messages qui ne peuvent pas être traités
- **`threading.Lock`** dans `PipelineMetrics` – métriques sans race condition
- **`q.join()`** – attente de vidage complet avant arrêt

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer le projet

```bash
cd TP5
python -m src.main
```

Les sorties sont dans `logs/pipeline.log`, `outputs/valid_readings.csv` et `outputs/dead_letters.json`.