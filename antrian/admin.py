from django.contrib import admin
from .models import Queue, Ticket, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'subscription_tier', 'subscription_expires_at', 'created_at']
    list_filter = ['subscription_tier', 'created_at']
    search_fields = ['user__email', 'user__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Queue)
class QueueAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'owner', 'current_number', 'last_issued_number', 'created_at']
    list_filter = ['created_at', 'owner']
    search_fields = ['name', 'id', 'owner__email']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['number', 'queue', 'created_at', 'device_id']
    list_filter = ['queue', 'created_at']
    search_fields = ['number', 'device_id']

