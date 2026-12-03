from django.urls import path
from . import views

urlpatterns = [
    path('usuarios/', views.usuarios , name="usuarios"),
    
    path('sair/', views.logout, name="logout"),
    
    path('', views.login , name="login"),
    
    path('cadastro/', views.cadastro , name="cadastro"),
]
