from django.urls import path

from . import views

urlpatterns = [
    path('', views.ticket_list, name='ticket_list'),
    path('new/', views.ticket_create, name='ticket_create'),
    path('<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('<int:ticket_id>/diagnose/', views.diagnose_ticket, name='diagnose_ticket'),
    path('<int:ticket_id>/escalate/', views.escalate_ticket, name='escalate_ticket'),
    path('<int:ticket_id>/resolve/', views.resolve_ticket, name='resolve_ticket'),
]
