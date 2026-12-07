from django.contrib import admin

from .models import Equipe, Jogador

admin.site.register([Equipe, Jogador])
