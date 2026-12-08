from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from contas.views import home

urlpatterns = [
    path('', home, name='home'),
    path('contas/', include('contas.urls')),
    path('modalidades/', include('modalidades.urls')),
    path('campeonatos/', include('campeonatos.urls')),
    path('equipes/', include('equipes.urls')),
    path('jogadores/', include('equipes.jogadores_urls')),
    path('inscricoes/', include('inscricoes.urls')),
    path('partidas/', include('campeonatos.partidas_urls')),
    path('admin/', admin.site.urls),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
