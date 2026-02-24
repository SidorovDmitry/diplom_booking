from django.contrib import admin
from .models import Table, Booking

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ['number', 'capacity', 'table_type', 'location', 'is_available']
    list_filter = ['table_type', 'location', 'is_available']
    search_fields = ['number', 'description']

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'table', 'date', 'time', 'guests', 'status']
    list_filter = ['status', 'date', 'table__table_type']
    search_fields = ['user__username', 'table__number']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'
