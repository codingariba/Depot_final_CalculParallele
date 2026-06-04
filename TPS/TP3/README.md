# TP3 – Serveur Multi-Clients avec Relais inter-serveurs

## Objectif

Mettre en place un système réseau à deux serveurs : `server1` gère les connexions des étudiants clients, collecte 6 notes chacun, calcule leur moyenne et transmet les résultats à `server2` qui agrège et affiche le classement final.

## Contenu

```
TP3/
├── server1.py     # Serveur principal : reçoit clients, calcule moyennes
├── server2.py     # Serveur secondaire : reçoit et affiche les moyennes
├── client1.py     # Client étudiant : envoie 6 notes via TCP
├── client2.py     # Client alternatif (version simplifiée)
└── data/
    └── resultats.txt   # Fichier de log des résultats
```

## Architecture

```
Client1 (étudiant) ──TCP:5000──► Server1 ──TCP:5001──► Server2
Client2 (étudiant) ──TCP:5000──►   │                      │
                                   │ logs.txt              │ affichage
                                   └────────────────────────────────►
```

## Protocole d'interaction

Le client envoie **6 notes** au format `Module Semestre Note` (ex: `Math S1 14.5`).  
Le serveur valide chaque note et répond en temps réel, puis envoie la moyenne finale.

### Règles de validation
- Le nom du module doit être alphabétique
- Le semestre doit commencer par `S` (ex: `S1`, `S2`)
- La note doit être un nombre entre 0 et 20

## Concepts clés

- **Multi-threading** – un thread par client (`threading.Thread`)
- **`threading.Lock`** – protection du dictionnaire `clients_moyennes` partagé
- **Relais inter-serveurs** – `server1` se connecte à `server2` comme client TCP
- **`signal.SIGINT`** – arrêt propre avec Ctrl+C
- **FIFO** – les clients sont traités dans leur ordre de connexion

## Prérequis

- Python 3.10+
- Réseau local (les clients et serveurs peuvent tourner sur des machines différentes)
- Aucune dépendance externe

## Lancer le projet

### 1. Démarrer server2 (doit être en attente en premier)

```bash
python server2.py
```

### 2. Démarrer server1

```bash
python server1.py
```

### 3. Connecter des clients

```bash
# Modifier l'IP dans client1.py si nécessaire (HOST = "10.12.x.x")
python client1.py
```

## Exemple de session client

```
Entrez note 1 (Module Semestre Note): Math S1 14
Note acceptée: Math S1 14.0
Entrez note 2 (Module Semestre Note): Info S1 16
Note acceptée: Info S1 16.0
...
Moyenne = 15.33
```