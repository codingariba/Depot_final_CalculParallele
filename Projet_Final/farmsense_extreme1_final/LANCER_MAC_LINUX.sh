#!/bin/bash
echo "========================================"
echo "  FarmSense - Demarrage automatique"
echo "========================================"
echo ""
echo "Installation de Flask..."
pip install flask
echo ""
echo "Lancement du serveur..."
cd dashboard
python app.py
