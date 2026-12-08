from django.urls import path

from . import views

app_name = 'inscricoes'

urlpatterns = [
    path('', views.inscricao_list, name='list'),
    path('nova/', views.inscricao_create, name='create'),
    path('<int:pk>/', views.inscricao_detail, name='detail'),
    path('<int:pk>/editar/', views.inscricao_update, name='update'),
    path('<int:pk>/excluir/', views.inscricao_delete, name='delete'),
]
