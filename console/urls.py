from django.urls import path
from . import views
urlpatterns = [
    path('', views.console_dashboard, name='console_dashboard'),
    path('api/query/', views.execute_ai_query, name='execute_ai_query'),
]
