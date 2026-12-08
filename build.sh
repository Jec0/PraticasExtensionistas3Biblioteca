#!/usr/bin/env bash
set -o errexit

cd codigo

pip install -r requirements.txt

python manage.py collectstatic --no-input

python manage.py migrate

python manage.py criar_usuarios_demo

python manage.py seed_acervo --sem-capas

python manage.py importar_livros --alvo 500
