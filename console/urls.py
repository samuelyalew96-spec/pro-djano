from django.urls import path
from . import views
urlpatterns = [
    path('', views.console_dashboard, name='console_dashboard'),
    path('devices/<int:device_id>/ask/', views.ask, name='ask'),
    path('logs/<int:log_id>/approve/', views.approve, name='approve'),
    path('logs/<int:log_id>/reject/', views.reject, name='reject'),
    path('api/query/', views.execute_ai_query, name='execute_ai_query'),
    path('api/approve/<int:log_id>/', views.approve_command, name='approve_command'),
    path('api/reject/<int:log_id>/', views.reject_command, name='reject_command'),
    path('approve/<int:log_id>/', views.approve_command),
    path('reject/<int:log_id>/', views.reject_command),
]
