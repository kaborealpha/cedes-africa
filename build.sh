#!/usr/bin/env bash
# Script de build pour Render
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
python manage.py securiser_supabase
python manage.py creer_admin
python manage.py exemple_formation --si-vide
