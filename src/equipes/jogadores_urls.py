from django.urls import path

from . import views

app_name = 'jogadores'

urlpatterns = [
    path('', views.JogadorListView.as_view(), name='list'),
    path('novo/', views.JogadorCreateView.as_view(), name='create'),
    path('<int:pk>/', views.JogadorDetailView.as_view(), name='detail'),
    path('<int:pk>/editar/', views.JogadorUpdateView.as_view(), name='update'),
    path('<int:pk>/excluir/', views.JogadorDeleteView.as_view(), name='delete'),
]
