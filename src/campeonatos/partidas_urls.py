from django.urls import path

from . import views

app_name = 'partidas'

urlpatterns = [
    path('', views.partida_list, name='list'),
    path('nova/', views.partida_create, name='create'),
    path('<int:pk>/', views.partida_detail, name='detail'),
    path('<int:pk>/editar/', views.partida_update, name='update'),
    path('<int:pk>/excluir/', views.partida_delete, name='delete'),
]
