# TP1 – File d'attente et threading Python

## Objectif

Ce TP introduit les bases du calcul parallèle en Python via le module `threading` et la structure `queue.Queue`. Trois démos progressives illustrent la communication inter-threads, la gestion des erreurs et le monitoring en temps réel.

## Contenu

| Fichier      | Description |
|-------------|-------------|
| `demoa.py`  | Pipeline producteur/consommateur minimal avec `queue.Queue` |
| `demob.py`  | Mécanisme de retry avec dead-letter queue (DLQ) |
| `democ.py`  | Monitoring en temps réel : backlog, débit, latence moyenne |

## Concepts clés

- **`queue.Queue`** – file thread-safe pour la communication entre threads
- **`threading.Thread`** – création et synchronisation de threads
- **`threading.Event`** – signal d'arrêt propre (`stop.is_set()`)
- **`threading.Lock`** – protection de variables partagées (métriques)
- **Dead-letter queue** – capture des messages qui ont épuisé leurs tentatives de retry
- **`q.join()` / `task_done()`** – attente que tous les messages soient traités avant l'arrêt

## Prérequis

- Python 3.10+
- Aucune dépendance externe

## Lancer les démos

```bash
# Démo A – pipeline basique
python demoa.py

# Démo B – retry + dead-letter queue
python demob.py

# Démo C – monitoring temps réel (2 workers + 1 monitor)
python democ.py
```

## Architecture (Démo C)

```
Producer ──► Queue (maxsize=10) ──► Worker-0 ──► Metrics
                                └──► Worker-1 ──►
                                         ▲
                                    Monitor Thread
                                  (affiche toutes les 2s)
```

## Résultats attendus

- **Démo A** : 10 messages produits et consommés dans l'ordre
- **Démo B** : ~30 % de messages échouent, retentés jusqu'à 3 fois puis envoyés en DLQ
- **Démo C** : affichage périodique du backlog, du nombre traité et de la latence moyenne