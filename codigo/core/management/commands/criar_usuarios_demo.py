"""
Cria os usuários de demonstração documentados no README. Idempotente — usuários
já existentes não são alterados, então pode rodar a cada deploy.

Uso:
    python manage.py criar_usuarios_demo
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

USUARIOS_DEMO = [
    {"username": "admin", "password": "admin123", "email": "admin@biblioteca.com",
     "first_name": "", "is_staff": True, "is_superuser": True},
    {"username": "beatriz", "password": "leitora123", "email": "beatriz@exemplo.com",
     "first_name": "Beatriz", "is_staff": False, "is_superuser": False},
]


class Command(BaseCommand):
    help = "Cria os usuários de demonstração (admin e beatriz) se ainda não existirem."

    def handle(self, *args, **opcoes):
        for dados in USUARIOS_DEMO:
            self.criar_usuario(dict(dados))

    def criar_usuario(self, dados):
        if User.objects.filter(username=dados["username"]).exists():
            self.stdout.write(f"  já existe: {dados['username']}")
            return
        senha = dados.pop("password")
        usuario = User(**dados)
        usuario.set_password(senha)
        usuario.save()
        self.stdout.write(self.style.SUCCESS(f"  criado: {usuario.username}"))
