from django.contrib import admin

from .models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'reporter', 'device', 'status', 'created_at')
    list_filter = ('status',)
    readonly_fields = ('created_at',)
