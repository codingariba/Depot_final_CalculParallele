# TP7 – Broker de messages partitionné (style Kafka simplifié)

## Objectif

Implémenter un mini-broker de messages partitionné avec plusieurs consommateurs en groupe, gestion des offsets, stockage partitionné sur disque, et détection de hotspots (partitions surchargées).

## Contenu

```
TP7/
├── src/
│   ├── main.py          # Orchestration : broker, producteurs, consommateurs
│   ├── broker.py        # Broker – partitionnement par hash de clé
│   ├── consumers.py     # Consumer thread + assign() pour répartition des partitions
│   ├── events.py        # make_random_event() – générateur d'événements capteurs
│   ├── offsets.py       # OffsetStore – commit/lecture des offsets par consommateur
│   ├── storage.py       # Storage – écriture JSONL partitionnée par date/site
│   ├── metrics.py       # Metrics – lag, débit, état des consommateurs
│   └── partitioner.py   # Fonction de hash pour l'assignation de partition
├── demoA.py  demoB.py  demoC.py  demoD.py   # Scénarios de démo
├── state/
│   └── offsets.json     # Offsets commités par groupe
└── outputs/
    └── date=.../site=.../partition=N/events.jsonl
```

## Architecture

```
Producteur (thread) ──► Broker (4 partitions)
                           ├── Partition 0  ──► Consumer C0
                           ├── Partition 1  ──► Consumer C0
                           ├── Partition 2  ──► Consumer C1
                           └── Partition 3  ──► Consumer C1
                                                      │
                                               OffsetStore (commit tous les N msgs)
                                                      │
                                               Storage (JSONL par date/site/partition)
```

## Concepts clés

- **Partitionnement par clé** – `hash(sensor_id) % nb_partitions` garantit qu'un capteur va toujours dans la même partition
- **Consumer group** – répartition des partitions entre consommateurs (`assign()`)
- **Offset commit** – les consommateurs commitent leur position toutes les N lectures (at-least-once delivery)
- **Hotspot** – `sensor-HOT-01` est ajouté 30× dans la liste des capteurs pour simuler une partition chaude
- **Stockage partitionné** – format `outputs/date=YYYY-MM-DD/site=SITE-XX/partition=N/events.jsonl`

## Paramètres CLI

```bash
python -m src.main \
  --partitions 4 \
  --consumers 2 \
  --producer-rate 5 \      # ms entre publications
  --consumer-delay 80 \    # ms de traitement par message
  --commit-every 5 \       # commit offset toutes les 5 lectures
  --duration 30 \          # durée du run en secondes
  --group agri-stats
```

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer le projet

```bash
cd TP7
python -m src.main
```

### Démos

```bash
python demoA.py   # Partitionnement basique
python demoB.py   # Consumer group + rébalancement
python demoC.py   # Offset commit et reprise
python demoD.py   # Hotspot detection et métriques de lag
```

## Métriques affichées

| Métrique      | Description |
|--------------|-------------|
| `published`  | Total messages publiés |
| `consumed`   | Total messages consommés |
| `lag`        | Nombre de messages non encore consommés |
| `throughput` | Messages/sec |