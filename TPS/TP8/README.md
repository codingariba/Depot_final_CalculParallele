# TP8 – Système de commandes e-commerce avec broker partitionné

## Objectif

Implémenter un système de traitement de commandes e-commerce au Maroc, avec un mini-broker de messages partitionné par ville, deux consommateurs spécialisés (statistiques par ville et par livreur), et un dashboard live en console.

## Contenu

```
TP8/
├── main.py                         # Orchestration générale
├── broker/
│   └── mini_broker.py              # MiniBroker : 3 partitions, publish/consume
├── contracts/
│   ├── order.py                    # Order dataclass + validation (villes autorisées)
│   └── event.py                    # Event dataclass
├── producers/
│   └── event_producer.py           # EventProducer : publie les événements de commandes
├── service/
│   └── order_service.py            # OrderService : crée et fait avancer les commandes
├── consumers/
│   ├── consumer_a.py               # ConsumerA : statistiques par ville (partition 0)
│   └── consumer_b.py               # ConsumerB : statistiques par livreur (partition 1)
├── storage/
│   └── partitioned_store.py        # PartitionedStore : stockage JSONL par ville
├── dashboard/
│   └── dashboard.py                # Dashboard console (rafraîchi toutes les 2s)
├── data/
│   └── city=*/events.jsonl         # Données stockées par ville
└── offsets/
    └── offsets.json                # Offsets persistés par consommateur
```

## Architecture

```
OrderService
  └──► EventProducer ──► MiniBroker (3 partitions, clé = hash(city))
                              ├── Partition 0 ──► ConsumerA (stats par ville)
                              ├── Partition 1 ──► ConsumerB (stats par livreur)
                              └── Partition 2
                                        │
                                  PartitionedStore (JSONL)
                                        │
                                  Dashboard (console, 2s)
```

## Cycle de vie d'une commande

```
created → confirmed → shipped → delivered
```
Chaque transition génère un événement publié dans le broker.

## Villes supportées

`Fes`, `Casablanca`, `Rabat`, `Marrakech`, `Tanger`

## Concepts clés

- **Partitionnement par ville** – `hash(city) % 3` assure que tous les événements d'une ville vont dans la même partition
- **Offset persisté** – les consommateurs sauvegardent leur position dans `offsets/offsets.json` (at-least-once delivery)
- **ConsumerA vs ConsumerB** – séparation des responsabilités : vues métier distinctes sur le même flux
- **Dashboard live** – thread daemon qui réaffiche les stats toutes les 2 secondes
- **Validation métier** – `Order.validate()` rejette les commandes avec ville inconnue, montant ≤ 0, etc.

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer le projet

```bash
cd TP8
python main.py
```

## Exemple de sortie

```
[SERVICE RESPONSE] {'status': 'ok', 'order_id': 'ORD-...', 'city': 'Fes'}
[PRODUCER] order_created -> p1 offset 0
[PRODUCER] order_confirmed -> p1 offset 1
[A] order_created city=Fes
[B] courier=CR1 event=order_created

============================================================
                 LIVE DASHBOARD
============================================================
 Consumer A - By City:
   Fes: 3
   Casablanca: 2

 Consumer B - By Courier:
   CR1: 2
   CR2: 1
============================================================
```

## Données stockées

Les événements sont persistés dans `data/city=<ville>/events.jsonl`, un JSON par ligne :
```json
{"order_id": "ORD-abc", "city": "Fes", "event_type": "order_created", "amount": 245.0, "event_time": "2026-05-12T..."}
```