import random
import string
import uuid
from datetime import timedelta

from bs4 import BeautifulSoup
from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.humanize.templatetags.humanize import intcomma
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from modeltranslation.utils import auto_populate


class UserProfile(models.Model):
    """Extended user profile to track AI usage and other user-specific data"""
    USER_TIER_CHOICES = [
        ('free', _('Free')),
        ('basic', _('Basic')),
        ('premium', _('Premium')),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='event_profile')
    user_tier = models.CharField(max_length=10, choices=USER_TIER_CHOICES, default='free', help_text=_('User tier level'))
    ai_descriptions_generated = models.PositiveIntegerField(default=0, help_text=_('Number of AI descriptions generated'))
    ai_design_credits = models.PositiveIntegerField(default=100, help_text=_('Number of AI design credits remaining'))
    ai_designs_generated = models.PositiveIntegerField(default=0, help_text=_('Number of AI designs generated'))
    credits_balance = models.PositiveIntegerField(default=0, help_text=_('Current AI credits balance (0 for free users)'))
    subscription_ai_credits = models.PositiveIntegerField(default=0, help_text=_('AI credits from subscription (reset when subscription ends)'))
    magic_credits = models.PositiveIntegerField(default=0, help_text=_('Permanent AI credits that never expire'))
    signup_bonus_credits = models.PositiveIntegerField(default=10, help_text=_('Sign-up bonus magic credits for free users'))
    signup_bonus_expires_at = models.DateTimeField(null=True, blank=True, help_text=_('When sign-up bonus credits expire'))
    last_credits_reset_date = models.DateTimeField(default=timezone.now, help_text=_('Last date credits were reset'))
    events_deleted_count = models.PositiveIntegerField(default=0, help_text=_('Number of events deleted by this user'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    signup_bonus_shown = models.BooleanField(default=False, help_text=_('Whether the signup bonus popup has been shown'))

    def setup_signup_bonus(self):
        """Set up sign-up bonus for new users"""
        if self.user_tier == 'free' and not self.signup_bonus_shown:
            self.signup_bonus_credits = 10
            self.signup_bonus_expires_at = timezone.now() + timedelta(days=7)
            self.signup_bonus_shown = True
            self.save()

    def get_total_ai_credits(self):
        """Get total AI credits available"""
        return self.ai_design_credits + self.credits_balance + self.subscription_ai_credits + self.magic_credits + self.signup_bonus_credits

    def get_remaining_ai_credits(self):
        """Get remaining AI credits"""
        return self.get_total_ai_credits()

    def has_credits(self):
        """Check if user has any credits"""
        return self.get_total_ai_credits() > 0

    def use_credit(self):
        """Use one AI credit"""
        if self.ai_design_credits > 0:
            self.ai_design_credits -= 1
        elif self.credits_balance > 0:
            self.credits_balance -= 1
        elif self.subscription_ai_credits > 0:
            self.subscription_ai_credits -= 1
        elif self.magic_credits > 0:
            self.magic_credits -= 1
        elif self.signup_bonus_credits > 0:
            self.signup_bonus_credits -= 1
        else:
            return False
        self.save()
        return True

    def add_credits(self, amount):
        """Add credits to user"""
        self.credits_balance += amount
        self.save()

    def get_signup_bonus_time_remaining_detailed(self):
        """Get detailed signup bonus time remaining"""
        if not self.signup_bonus_expires_at:
            return None
        
        remaining = self.signup_bonus_expires_at - timezone.now()
        if remaining.total_seconds() <= 0:
            return None
        
        days = remaining.days
        hours = remaining.seconds // 3600
        minutes = (remaining.seconds % 3600) // 60
        
        return {
            'days': days,
            'hours': hours,
            'minutes': minutes,
            'total_seconds': int(remaining.total_seconds())
        }

    def get_total_available_credits(self):
        """Get total available credits including signup bonus"""
        return self.get_total_ai_credits()

    def days_until_reset(self):
        """Get days until credits reset"""
        if self.user_tier == 'free':
            return None
        
        next_reset = self.last_credits_reset_date + timedelta(days=30)
        remaining = next_reset - timezone.now()
        return max(0, remaining.days)

    def __str__(self):
        return f"{self.user.username}'s profile"

    class Meta:
        verbose_name = _('User Profile')
        verbose_name_plural = _('User Profiles')


class Event(models.Model):
    """Event model - similar to Store but for events and reservations"""
    EVENT_TYPE_CHOICES = [
        ('wedding', _('Wedding')),
        ('birthday', _('Birthday')),
        ('aqiqah', _('Aqiqah')),
        ('baby_shower', _('Baby Shower')),
        ('graduation', _('Graduation')),
        ('farewell', _('Farewell')),
        ('corporate', _('Corporate')),
        ('seasonal', _('Seasonal')),
        ('other', _('Other')),
    ]
    
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(_('Event Name'), max_length=100, unique=True)
    slug = models.SlugField(_('URL Slug'), max_length=100, unique=True, blank=True)
    description = models.TextField(_('Description'), blank=True, null=True)
    event_type = models.CharField(_('Event Type'), max_length=20, choices=EVENT_TYPE_CHOICES, default='other')
    event_date = models.DateTimeField(_('Event Date & Time'), null=True, blank=True)
    venue = models.CharField(_('Venue'), max_length=200, blank=True, null=True)
    venue_address = models.TextField(_('Venue Address'), blank=True, null=True)
    google_maps_link = models.URLField(_('Google Maps Link'), blank=True, null=True)
    dress_code = models.CharField(_('Dress Code'), max_length=100, blank=True, null=True)
    contact_number = models.CharField(_('Contact Number'), max_length=20, blank=True, null=True, help_text=_('Contact number for RSVP inquiries'))
    event_image = models.ImageField(_('Event Cover Image'), upload_to='event_images/', blank=True, null=True)
    theme = models.ForeignKey('Theme', on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text=_('Expiration time for anonymous events'))
    session_key = models.CharField(max_length=40, null=True, blank=True, help_text=_('Session key for anonymous events'))
    is_claimed = models.BooleanField(default=False, help_text=_('Whether the event has been claimed by a user'))
    visible_in_explore = models.BooleanField(default=False, help_text=_('Whether the event appears in browse/explore'))
    views = models.PositiveIntegerField(default=0)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, through='EventLike', related_name='liked_events')
    followers = models.ManyToManyField(settings.AUTH_USER_MODEL, through='EventFollower', related_name='followed_events', blank=True)
    is_public = models.BooleanField(default=False, help_text=_('Whether the event is publicly listed'))
    rsvp_enabled = models.BooleanField(default=False, help_text=_('Whether RSVP is enabled for this event'))
    max_guests = models.PositiveIntegerField(null=True, blank=True, help_text=_('Maximum number of guests allowed'))

    def save(self, *args, **kwargs):
        # Check if we should bypass auto-slug generation
        bypass_slug_generation = kwargs.pop('bypass_slug_generation', False)
        
        if not bypass_slug_generation:
            # Always regenerate slug when name changes to ensure URL consistency
            if self.name:
                # Create URL slug by replacing spaces with hyphens and removing other invalid characters
                import re
                name_lower = self.name.lower().strip()
                new_slug = re.sub(r'[^a-zA-Z0-9\s\-_]', '', name_lower)  # Remove invalid chars except spaces
                new_slug = re.sub(r'\s+', '-', new_slug)  # Replace spaces with hyphens
                new_slug = re.sub(r'-+', '-', new_slug)  # Replace multiple hyphens with single
                new_slug = new_slug.strip('-')  # Remove leading/trailing hyphens
                
                if new_slug != self.slug:
                    # Ensure slug uniqueness
                    original_slug = new_slug
                    counter = 1
                    while Event.objects.filter(slug=new_slug).exclude(id=self.id).exists():
                        new_slug = f"{original_slug}-{counter}"
                        counter += 1
                    self.slug = new_slug
            elif not self.slug:
                # Fallback if name is empty
                self.slug = f"event-{self.id or 'new'}"
        super().save(*args, **kwargs)

    def get_url_identifier(self):
        """Get the best URL identifier for this event (prioritize slug over name)"""
        return (self.slug and self.slug.strip()) or str(self.id)

    def get_absolute_url(self):
        """Returns the event invitation URL"""
        return reverse('events:event_invitation', kwargs={'event_name': self.get_url_identifier()})
    
    def get_rsvp_url(self):
        """Returns the RSVP page URL"""
        return reverse('events:event_rsvp', kwargs={'event_name': self.get_url_identifier()})

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']

    def get_share_url(self, request=None):
        """Get the appropriate share URL based on user type"""
        if hasattr(self.owner, 'is_premium_user') and self.owner.is_premium_user():
            # For Premium users, check if name is reserved
            from .validators import get_reserved_rule_names
            reserved_names = get_reserved_rule_names()
            if self.name.lower() not in reserved_names:
                # Use clean URL for Premium users with non-reserved names
                if request:
                    return request.build_absolute_uri(f'/{self.name}/')
                else:
                    return f'/{self.name}/'
        
        # Fallback to shared URL for free users or reserved names
        if request:
            return request.build_absolute_uri(f'/event/{self.get_url_identifier()}/')
        else:
            return f'/event/{self.get_url_identifier()}/'

    def get_likes_count(self):
        return self.likes.count()

    def is_liked_by(self, user):
        if not user.is_authenticated:
            return False
        return self.likes.filter(id=user.id).exists()

    @property
    def followers_count(self):
        return self.followers.count()
    
    def is_expired(self):
        """Check if event has expired (for anonymous events)"""
        if not self.expires_at:
            return False
        return timezone.now() > self.expires_at
    
    def is_anonymous(self):
        """Check if this is an anonymous event (no owner)"""
        return self.owner is None
    
    def can_be_claimed(self):
        """Check if event can be claimed (anonymous and not expired)"""
        return (self.owner is None and 
                not self.is_claimed and 
                not self.is_expired())
    
    def claim_for_user(self, user):
        """Claim this event for a specific user"""
        if not self.can_be_claimed():
            return False, "Event cannot be claimed"
        
        # Check user's event limit
        if hasattr(user, 'premium_subscription') and user.premium_subscription.is_active:
            max_events = 5
        else:
            max_events = 1
        
        existing_events = Event.objects.filter(
            owner=user,
            is_claimed=True,
            visible_in_explore=True
        ).count()
        
        if existing_events >= max_events:
            return False, f"You have reached the maximum limit of {max_events} events"
        
        # Claim the event
        self.owner = user
        self.is_claimed = True
        self.visible_in_explore = True
        self.expires_at = None  # Make it permanent
        self.session_key = None  # Clear session key
        self.save()
        
        return True, f"Event '{self.name}' claimed successfully"

    def get_rsvp_count(self):
        """Get total RSVP count"""
        return self.rsvps.filter(response='yes').count()

    def get_rsvp_list(self):
        """Get list of confirmed RSVPs"""
        return self.rsvps.filter(response='yes').order_by('created_at')

    def get_countdown_days(self):
        """Get days until event"""
        if not self.event_date:
            return None
        now = timezone.now()
        if self.event_date <= now:
            return 0
        return (self.event_date - now).days


class EventView(models.Model):
    """Track unique event views per user"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')
        verbose_name = _('Event View')
        verbose_name_plural = _('Event Views')

    def __str__(self):
        return f"{self.user.username} viewed {self.event.name}"


class EventLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')


class EventFollower(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey('Event', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')

    def __str__(self):
        return f"{self.user.username} follows {self.event.name}"


class RSVP(models.Model):
    """RSVP model for guest responses"""
    RESPONSE_CHOICES = [
        ('yes', _('Yes, I will attend')),
        ('no', _('No, I cannot attend')),
        ('maybe', _('Maybe')),
    ]
    
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='rsvps')
    guest_name = models.CharField(_('Guest Name'), max_length=100)
    guest_email = models.EmailField(_('Guest Email'), blank=True, null=True)
    guest_phone = models.CharField(_('Guest Phone'), max_length=20, blank=True, null=True)
    response = models.CharField(_('Response'), max_length=10, choices=RESPONSE_CHOICES)
    number_of_guests = models.PositiveIntegerField(_('Number of Guests'), default=1)
    message = models.TextField(_('Message'), blank=True, null=True, help_text=_('Optional message for the host'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_confirmed = models.BooleanField(default=False, help_text=_('Whether the RSVP has been confirmed by the host'))

    def __str__(self):
        return f"{self.guest_name} - {self.get_response_display()} for {self.event.name}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('RSVP')
        verbose_name_plural = _('RSVPs')


class EventPhoto(models.Model):
    """Event photos for gallery"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(_('Photo'), upload_to='event_photos/')
    caption = models.CharField(_('Caption'), max_length=200, blank=True, null=True)
    is_cover = models.BooleanField(default=False, help_text=_('Whether this is the cover photo'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Photo for {self.event.name}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Event Photo')
        verbose_name_plural = _('Event Photos')


class Guestbook(models.Model):
    """Guestbook entries for events"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='guestbook_entries')
    guest_name = models.CharField(_('Guest Name'), max_length=100)
    guest_email = models.EmailField(_('Guest Email'), blank=True, null=True)
    message = models.TextField(_('Message'))
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True, help_text=_('Whether the message is approved for display'))

    def __str__(self):
        return f"Guestbook entry by {self.guest_name} for {self.event.name}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Guestbook Entry')
        verbose_name_plural = _('Guestbook Entries')


class Theme(models.Model):
    """Invitation themes/templates"""
    name = models.CharField(max_length=100, unique=True)
    display_name = models.CharField(max_length=100)
    description = models.TextField()
    preview_image = models.ImageField(upload_to='theme_previews/', blank=True, null=True)
    template_path = models.CharField(max_length=200, help_text="Path to the theme template file")
    is_active = models.BooleanField(default=True)
    user_access = models.CharField(
        max_length=20, 
        choices=[
            ('all', _('All Users')),
            ('premium', _('Premium Only')),
            ('purchased', _('Purchased Only')),
        ],
        default='all',
        help_text=_('Which users can access this theme')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['display_name']
    
    def __str__(self):
        return self.display_name
    
    def get_absolute_url(self):
        return reverse('events:theme_detail', kwargs={'theme_name': self.name})
    
    def requires_credits(self):
        """Check if this theme requires credits to use"""
        return self.name == 'premium'
    
    def get_credit_cost(self):
        """Get the number of credits required for this theme"""
        return 1 if self.requires_credits() else 0
    
    def is_available_to_user(self, user):
        """Check if this theme is available to the user"""
        if not user.is_authenticated:
            return self.user_access == 'all' and not self.requires_credits()
        
        # Check user access level
        if self.user_access == 'all':
            # All users can access
            if self.requires_credits():
                from .models import PurchasedTheme
                return PurchasedTheme.objects.filter(user=user, theme=self).exists()
            return True
        elif self.user_access == 'premium':
            # Only premium users can access
            if not user.is_premium_user():
                return False
            if self.requires_credits():
                from .models import PurchasedTheme
                return PurchasedTheme.objects.filter(user=user, theme=self).exists()
            return True
        elif self.user_access == 'purchased':
            # Only users who purchased can access
            from .models import PurchasedTheme
            return PurchasedTheme.objects.filter(user=user, theme=self).exists()
        
        return False


class PurchasedTheme(models.Model):
    """Track which themes users have purchased"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchased_themes')
    theme = models.ForeignKey(Theme, on_delete=models.CASCADE, related_name='purchases')
    purchased_at = models.DateTimeField(auto_now_add=True)
    credits_paid = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('user', 'theme')
        ordering = ['-purchased_at']

    def __str__(self):
        return f"{self.user.username} - {self.theme.display_name}"


class PremiumSubscription(models.Model):
    """Premium subscription model"""
    SUBSCRIPTION_STATUS = [
        ('active', _('Active')),
        ('expired', _('Expired')),
        ('pending', _('Pending Payment')),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='premium_subscription')
    status = models.CharField(max_length=20, choices=SUBSCRIPTION_STATUS, default='pending')
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, default=99000)  # 99k/month
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.status}"
    
    @property
    def is_active(self):
        if self.status == 'active' and self.end_date:
            return timezone.now() < self.end_date
        return False
    
    @property
    def days_remaining(self):
        if self.is_active and self.end_date:
            return (self.end_date - timezone.now()).days
        return 0
    
    def activate_subscription(self, months=1):
        """Activate subscription for specified months"""
        self.status = 'active'
        self.start_date = timezone.now()
        self.end_date = self.start_date + timedelta(days=30 * months)
        self.save()
    
    def extend_subscription(self, months=1):
        """Extend existing subscription"""
        if self.is_active:
            self.end_date += timedelta(days=30 * months)
        else:
            self.activate_subscription(months)
        self.save()


# Signal to create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        profile = UserProfile.objects.create(user=instance)
        # Set up sign-up bonus for free users
        profile.setup_signup_bonus()
    else:
        # Ensure profile exists and has proper signup bonus
        profile, created = UserProfile.objects.get_or_create(user=instance)
        if created:
            # Only set up signup bonus for newly created profiles
            profile.setup_signup_bonus()

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'event_profile'):
        instance.event_profile.save()
    else:
        profile = UserProfile.objects.create(user=instance)
        # Set up sign-up bonus for free users
        profile.setup_signup_bonus()


# User model extensions
def is_premium_user(self):
    """Check if user has premium tier"""
    try:
        return hasattr(self, 'event_profile') and self.event_profile.user_tier == 'premium'
    except AttributeError:
        return False

def is_basic_user(self):
    """Check if user has basic tier"""
    try:
        return hasattr(self, 'event_profile') and self.event_profile.user_tier == 'basic'
    except AttributeError:
        return False

def is_free_user(self):
    """Check if user has free tier"""
    try:
        return hasattr(self, 'event_profile') and self.event_profile.user_tier == 'free'
    except AttributeError:
        return False

def get_user_tier(self):
    """Get the user's tier level"""
    try:
        return self.event_profile.user_tier
    except AttributeError:
        return 'free'

def get_event_limit(self):
    """Get the maximum number of events a user can create"""
    if self.is_premium_user():
        return 5  # Premium users get 5 events
    else:
        return 1  # Free users get 1 event

def get_remaining_event_slots(self):
    """Get the number of remaining event slots for the user"""
    current_events = Event.objects.filter(owner=self).count()
    return max(0, self.get_event_limit() - current_events)

def can_create_event(self):
    """Check if user can create a new event"""
    return self.get_remaining_event_slots() > 0

# Monkey patch User model
User.add_to_class('is_premium_user', is_premium_user)
User.add_to_class('is_basic_user', is_basic_user)
User.add_to_class('is_free_user', is_free_user)
User.add_to_class('get_user_tier', get_user_tier)
User.add_to_class('get_event_limit', get_event_limit)
User.add_to_class('get_remaining_event_slots', get_remaining_event_slots)
User.add_to_class('can_create_event', can_create_event)
