from django.urls import path

from . import views

app_name = 'jogadores'

urlpatterns = [
    path('', views.jogador_list, name='list'),
    path('novo/', views.jogador_create, name='create'),
    path('<int:pk>/', views.jogador_detail, name='detail'),
    path('<int:pk>/editar/', views.jogador_update, name='update'),
    path('<int:pk>/excluir/', views.jogador_delete, name='delete'),
]
