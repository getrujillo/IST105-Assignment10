from django.urls import path
from . import views

urlpatterns = [
    path('', views.continent_search, name='continent_search'),
    path('history/', views.view_history, name='view_history'),
]
