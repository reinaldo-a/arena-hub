from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

USUARIOS = [
    {'username': 'admin', 'password': 'admin123', 'is_staff': True, 'is_superuser': True},
    {'username': 'visitante', 'password': 'visitante123', 'is_staff': False, 'is_superuser': False},
]


class Command(BaseCommand):
    help = 'Cria as contas de teste descritas no README (admin e visitante).'

    def handle(self, *args, **options):
        User = get_user_model()
        for dados in USUARIOS:
            dados = dados.copy()
            senha = dados.pop('password')
            usuario, criado = User.objects.get_or_create(username=dados['username'], defaults=dados)
            if criado:
                usuario.set_password(senha)
                usuario.save()
                self.stdout.write(self.style.SUCCESS(f'Usuário "{usuario.username}" criado.'))
            else:
                self.stdout.write(f'Usuário "{usuario.username}" já existe.')
