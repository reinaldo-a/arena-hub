from django.urls import path

from . import views

app_name = 'inscricoes'

urlpatterns = [
    path('', views.InscricaoListView.as_view(), name='list'),
    path('nova/', views.InscricaoCreateView.as_view(), name='create'),
    path('<int:pk>/', views.InscricaoDetailView.as_view(), name='detail'),
    path('<int:pk>/editar/', views.InscricaoUpdateView.as_view(), name='update'),
    path('<int:pk>/excluir/', views.InscricaoDeleteView.as_view(), name='delete'),
]
