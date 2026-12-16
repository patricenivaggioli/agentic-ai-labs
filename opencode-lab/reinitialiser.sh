#!/usr/bin/env bash
# Efface les réservations faites pendant le lab.
cd "$(dirname "$0")" && echo "[]" > donnees/reservations.json && echo "Réservations effacées."
