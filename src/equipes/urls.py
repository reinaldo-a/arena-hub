from django.urls import path

from . import views

app_name = 'equipes'

urlpatterns = [
    path('', views.equipe_list, name='list'),
    path('nova/', views.equipe_create, name='create'),
    path('<int:pk>/', views.equipe_detail, name='detail'),
    path('<int:pk>/editar/', views.equipe_update, name='update'),
    path('<int:pk>/excluir/', views.equipe_delete, name='delete'),
]
