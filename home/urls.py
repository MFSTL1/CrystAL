from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home'),  # Strona główna
    path('about/', views.about_page, name='about'), # O nas
    path('contact/', views.contact_page, name='contact'), # Kontakt
path('algorithm_config/<str:algorithm_name>/', views.algorithm_config_view, name='algorithm_config'), # Konfiguracja algorytmu
    path('instructions/', views.instructions_page, name='instructions')
]
