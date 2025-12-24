from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import (
    Event, EventView, EventLike, EventFollower, RSVP, EventPhoto, 
    Guestbook, Theme, PurchasedTheme, PremiumSubscription, UserProfile
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'user_tier', 'ai_design_credits', 'magic_credits', 'created_at']
    list_filter = ['user_tier', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'event_type', 'event_date', 'is_public', 'rsvp_enabled', 'views', 'created_at']
    list_filter = ['event_type', 'is_public', 'rsvp_enabled', 'created_at']
    search_fields = ['name', 'description', 'owner__username']
    readonly_fields = ['slug', 'views', 'created_at', 'updated_at']
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'slug', 'description', 'event_type', 'owner')
        }),
        (_('Event Details'), {
            'fields': ('event_date', 'venue', 'venue_address', 'google_maps_link', 'dress_code', 'contact_number')
        }),
        (_('Media'), {
            'fields': ('event_image', 'theme')
        }),
        (_('Settings'), {
            'fields': ('is_public', 'rsvp_enabled', 'max_guests', 'visible_in_explore')
        }),
        (_('Statistics'), {
            'fields': ('views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(RSVP)
class RSVPAdmin(admin.ModelAdmin):
    list_display = ['guest_name', 'event', 'response', 'number_of_guests', 'created_at']
    list_filter = ['response', 'created_at']
    search_fields = ['guest_name', 'guest_email', 'event__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(EventPhoto)
class EventPhotoAdmin(admin.ModelAdmin):
    list_display = ['event', 'is_cover', 'created_at']
    list_filter = ['is_cover', 'created_at']
    search_fields = ['event__name', 'caption']


@admin.register(Guestbook)
class GuestbookAdmin(admin.ModelAdmin):
    list_display = ['guest_name', 'event', 'is_approved', 'created_at']
    list_filter = ['is_approved', 'created_at']
    search_fields = ['guest_name', 'guest_email', 'event__name', 'message']


@admin.register(Theme)
class ThemeAdmin(admin.ModelAdmin):
    list_display = ['name', 'display_name', 'user_access', 'is_active', 'created_at']
    list_filter = ['user_access', 'is_active', 'created_at']
    search_fields = ['name', 'display_name', 'description']


@admin.register(PurchasedTheme)
class PurchasedThemeAdmin(admin.ModelAdmin):
    list_display = ['user', 'theme', 'credits_paid', 'purchased_at']
    list_filter = ['purchased_at']
    search_fields = ['user__username', 'theme__display_name']


@admin.register(PremiumSubscription)
class PremiumSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'status', 'start_date', 'end_date', 'monthly_price']
    list_filter = ['status', 'start_date', 'end_date']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(EventView)
class EventViewAdmin(admin.ModelAdmin):
    list_display = ['user', 'event', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'event__name']


@admin.register(EventLike)
class EventLikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'event', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'event__name']


@admin.register(EventFollower)
class EventFollowerAdmin(admin.ModelAdmin):
    list_display = ['user', 'event', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'event__name']
