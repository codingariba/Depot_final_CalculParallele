# TP6 – Stream Processing avec fenêtres temporelles et checkpointing

## Objectif

Traiter un flux d'événements de présence (badge in/out) en temps réel avec des fenêtres temporelles glissantes, un système de checkpoint pour la reprise sur panne, et un calcul de présence par matricule.

## Contenu

```
TP6/
├── src/
│   ├── main.py          # Pipeline principal : source → processor → attendance
│   ├── events.py        # Event – dataclass d'un événement de flux
│   ├── source.py        # EventSource – injecte les événements dans la queue
│   ├── processor.py     # StreamProcessor – fenêtres temporelles, agrégats
│   ├── attendance.py    # AttendanceSystem – suivi de présence par matricule
│   ├── checkpoint.py    # Persistance de l'état pour reprise sur panne
│   ├── metrics.py       # Compteurs de flux (traités, tardifs, supprimés)
│   ├── sink.py          # Écriture des résultats dans des fichiers
│   └── windowing.py     # (placeholder) helpers de fenêtrage
├── demoA.py  demoB.py  demoC.py  demoD.py   # Démos isolées
├── data/
│   └── events.json      # Dataset : événements de badge
├── checkpoints/
│   └── state.json       # État sauvegardé pour reprise
└── outputs/
    ├── attendance.json   # Présence par matricule
    ├── windows.json      # Agrégats par fenêtre temporelle
    ├── aggregates.json   # Statistiques globales
    ├── late_events.json  # Événements arrivés hors fenêtre
    └── dropped.json      # Événements supprimés
```

## Architecture du pipeline

```
data/events.json
       │
  EventSource (thread)
       │ queue.Queue
  StreamProcessor
   ├── fenêtres de 120s par (matricule, window_key)
   ├── flush des fenêtres fermées
   └── détection events tardifs
  AttendanceSystem
   └── calcul entrée/sortie, durée de présence
       │
  Fichiers outputs/
```

## Concepts clés

- **Fenêtres temporelles fixes** – groupement des événements par tranche de 120 secondes
- **Event tardif (late event)** – événement arrivé après la fermeture de sa fenêtre
- **Checkpoint** – sauvegarde périodique de l'état pour reprise après crash
- **Système de présence** – suivi badge-in / badge-out par matricule
- **`queue.Queue`** – découplage source/processor

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer le projet

```bash
cd TP6
python -m src.main
# ou
python src/main.py
```

### Démos isolées

```bash
python demoA.py   # Fenêtrage basique
python demoB.py   # Gestion des events tardifs
python demoC.py   # Checkpoint / reprise
python demoD.py   # Agrégation multi-fenêtres
```

## Format des événements d'entrée

```json
{
  "event_id": "EVT-001",
  "matricule": "M12345",
  "etablissement": "FST-Fes",
  "event_type": "badge_in",
  "timestamp": 1713100800
}
```

## Sorties

- `outputs/attendance.json` – enregistrement de présence par étudiant (heure d'entrée, sortie, durée)
- `outputs/windows.json` – agrégats par fenêtre temporelle (count, premiers/derniers events)