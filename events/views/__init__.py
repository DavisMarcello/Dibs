# Standard library imports
import json
import logging
from datetime import timedelta

# Django imports
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

# Local application imports
from ..models import Event, RSVP, Theme, UserProfile

# Logger setup
logger = logging.getLogger(__name__)


def guest_login(request):
    """Guest login - create anonymous session and redirect to event creation"""
    # Generate a unique session key for the guest
    import uuid
    session_key = str(uuid.uuid4())
    
    # Store guest session in request.session
    request.session['guest_session'] = session_key
    request.session['is_guest'] = True
    
    # Redirect to event creation page
    return redirect('events:event_create_anonymous')

def event_photo_delete(request, event_name, photo_id):
    """Delete photo from event"""
    return JsonResponse({'success': True, 'message': 'Photo deleted successfully'})

def event_photo_add(request, event_name):
    """Add photo to event"""
    return JsonResponse({'success': True, 'message': 'Photo added successfully'})

def event_photos(request, event_name):
    """Event photos view"""
    return JsonResponse({'photos': []})

def landing_page(request):
    """DIBS landing page - explains the platform and funnels users to create invitations"""
    # Get featured events for showcase
    featured_events = Event.objects.filter(
        visible_in_explore=True,
        is_public=True
    ).order_by('-views')[:6]
    
    # Get popular themes
    popular_themes = Theme.objects.filter(is_active=True)[:8]
    
    context = {
        'featured_events': featured_events,
        'popular_themes': popular_themes,
    }
    return render(request, 'events/landing_page.html', context)


def home(request):
    """Home page - shows user's events or redirects to landing"""
    if request.user.is_authenticated:
        return redirect('events:my_events')
    else:
        return redirect('events:landing_page')


@login_required
def my_events(request):
    """My Events page - shows user's created events"""
    events = Event.objects.filter(owner=request.user).order_by('-created_at')
    
    context = {
        'events': events,
        'can_create_event': request.user.can_create_event(),
        'remaining_slots': request.user.get_remaining_event_slots(),
    }
    return render(request, 'events/my_events.html', context)


def explore_events(request):
    """Explore Events page - public gallery of events"""
    events = Event.objects.filter(
        visible_in_explore=True,
        is_public=True
    ).order_by('-created_at')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        events = events.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(event_type__icontains=search_query)
        )
    
    # Filter by event type
    event_type = request.GET.get('type', '')
    if event_type:
        events = events.filter(event_type=event_type)
    
    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(events, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'event_type': event_type,
        'event_types': Event.EVENT_TYPE_CHOICES,
    }
    return render(request, 'events/explore_events.html', context)


def event_invitation(request, event_name):
    """Event invitation page - public view of event invitation"""
    event = get_object_or_404(Event, slug=event_name)
    
    # Track view
    if request.user.is_authenticated:
        from .models import EventView
        EventView.objects.get_or_create(user=request.user, event=event)
    
    event.views += 1
    event.save(update_fields=['views'])
    
    # Get RSVP count
    rsvp_count = event.get_rsvp_count()
    
    # Get guestbook entries
    guestbook_entries = event.guestbook_entries.filter(is_approved=True)[:10]
    
    context = {
        'event': event,
        'rsvp_count': rsvp_count,
        'guestbook_entries': guestbook_entries,
        'can_rsvp': event.rsvp_enabled,
        'days_until_event': event.get_countdown_days(),
    }
    return render(request, 'events/event_invitation.html', context)


def event_rsvp(request, event_name):
    """RSVP page for guests to respond to event invitation"""
    event = get_object_or_404(Event, slug=event_name)
    
    if not event.rsvp_enabled:
        messages.error(request, _('RSVP is not enabled for this event.'))
        return redirect('events:event_invitation', event_name=event_name)
    
    if request.method == 'POST':
        guest_name = request.POST.get('guest_name', '').strip()
        guest_email = request.POST.get('guest_email', '').strip()
        guest_phone = request.POST.get('guest_phone', '').strip()
        response = request.POST.get('response', '')
        number_of_guests = int(request.POST.get('number_of_guests', 1))
        message = request.POST.get('message', '').strip()
        
        if not guest_name or not response:
            messages.error(request, _('Please fill in all required fields.'))
            return redirect('events:event_rsvp', event_name=event_name)
        
        # Create RSVP
        rsvp = RSVP.objects.create(
            event=event,
            guest_name=guest_name,
            guest_email=guest_email if guest_email else None,
            guest_phone=guest_phone if guest_phone else None,
            response=response,
            number_of_guests=number_of_guests,
            message=message if message else None,
        )
        
        messages.success(request, _('Thank you for your RSVP!'))
        return redirect('events:event_invitation', event_name=event_name)
    
    context = {
        'event': event,
    }
    return render(request, 'events/event_rsvp.html', context)


@csrf_exempt
@require_POST
def submit_rsvp(request, event_name):
    """API endpoint for submitting RSVP"""
    try:
        event = get_object_or_404(Event, slug=event_name)
        
        if not event.rsvp_enabled:
            return JsonResponse({'error': 'RSVP is not enabled for this event'}, status=400)
        
        data = json.loads(request.body)
        
        guest_name = data.get('guest_name', '').strip()
        guest_email = data.get('guest_email', '').strip()
        guest_phone = data.get('guest_phone', '').strip()
        response = data.get('response', '')
        number_of_guests = int(data.get('number_of_guests', 1))
        message = data.get('message', '').strip()
        
        if not guest_name or not response:
            return JsonResponse({'error': 'Please fill in all required fields'}, status=400)
        
        # Create RSVP
        rsvp = RSVP.objects.create(
            event=event,
            guest_name=guest_name,
            guest_email=guest_email if guest_email else None,
            guest_phone=guest_phone if guest_phone else None,
            response=response,
            number_of_guests=number_of_guests,
            message=message if message else None,
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Thank you for your RSVP!',
            'rsvp_id': rsvp.id
        })
        
    except Exception as e:
        logger.error(f"Error submitting RSVP: {e}")
        return JsonResponse({'error': 'An error occurred while submitting your RSVP'}, status=500)


def event_guestbook(request, event_name):
    """Guestbook page for events"""
    event = get_object_or_404(Event, slug=event_name)
    
    if request.method == 'POST':
        guest_name = request.POST.get('guest_name', '').strip()
        guest_email = request.POST.get('guest_email', '').strip()
        message = request.POST.get('message', '').strip()
        
        if not guest_name or not message:
            messages.error(request, _('Please fill in all required fields.'))
            return redirect('events:event_guestbook', event_name=event_name)
        
        # Create guestbook entry
        from .models import Guestbook
        Guestbook.objects.create(
            event=event,
            guest_name=guest_name,
            guest_email=guest_email if guest_email else None,
            message=message,
        )
        
        messages.success(request, _('Thank you for your message!'))
        return redirect('events:event_guestbook', event_name=event_name)
    
    # Get guestbook entries
    guestbook_entries = event.guestbook_entries.filter(is_approved=True).order_by('-created_at')
    
    context = {
        'event': event,
        'guestbook_entries': guestbook_entries,
    }
    return render(request, 'events/event_guestbook.html', context)


@csrf_exempt
@require_POST
def submit_guestbook(request, event_name):
    """API endpoint for submitting guestbook entry"""
    try:
        event = get_object_or_404(Event, slug=event_name)
        
        data = json.loads(request.body)
        
        guest_name = data.get('guest_name', '').strip()
        guest_email = data.get('guest_email', '').strip()
        message = data.get('message', '').strip()
        
        if not guest_name or not message:
            return JsonResponse({'error': 'Please fill in all required fields'}, status=400)
        
        # Create guestbook entry
        from .models import Guestbook
        entry = Guestbook.objects.create(
            event=event,
            guest_name=guest_name,
            guest_email=guest_email if guest_email else None,
            message=message,
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Thank you for your message!',
            'entry_id': entry.id
        })
        
    except Exception as e:
        logger.error(f"Error submitting guestbook entry: {e}")
        return JsonResponse({'error': 'An error occurred while submitting your message'}, status=500)


def clean_event_view(request, event_slug):
    """Clean URL handler for events"""
    try:
        event = get_object_or_404(Event, slug=event_slug)
        return redirect('events:event_invitation', event_name=event_slug)
    except Http404:
        # Check if it's a reserved name
        from .validators import get_reserved_rule_names
        reserved_names = get_reserved_rule_names()
        if event_slug.lower() in reserved_names:
            raise Http404("Reserved name")
        raise Http404("Event not found")


# Placeholder views that need to be implemented
def event_create(request):
    """Create new event"""
    return render(request, 'events/event_create.html')


def event_detail(request, event_name):
    """Event detail page for owners"""
    return render(request, 'events/event_detail.html')


def event_edit(request, event_name):
    """Edit event"""
    return render(request, 'events/event_edit.html')


def event_delete(request, event_name):
    """Delete event"""
    return render(request, 'events/event_delete.html')


def event_like(request, event_name):
    """Like/unlike event"""
    return JsonResponse({'success': True})


def event_follow(request, event_name):
    """Follow/unfollow event"""
    return JsonResponse({'success': True})


def generate_event_qr(request, event_name):
    """Generate QR code for event"""
    return HttpResponse("QR Code")


def change_event_display_name(request, event_name):
    """Change event display name"""
    return render(request, 'events/change_event_name.html')


def report_event(request):
    """Report inappropriate event"""
    return render(request, 'events/report_event.html')


def profile(request):
    """User profile page"""
    return render(request, 'events/profile.html')


def dibs_magic(request):
    """DIBS Magic page"""
    return render(request, 'events/dibs_magic.html')


def daily_spin(request):
    """Daily spin page"""
    return render(request, 'events/daily_spin.html')


def purchase_credits(request):
    """Purchase credits page"""
    return render(request, 'events/purchase_credits.html')


def terms(request):
    """Terms of service"""
    return render(request, 'events/terms.html')


def privacy(request):
    """Privacy policy"""
    return render(request, 'events/privacy.html')


def contact(request):
    """Contact page"""
    return render(request, 'events/contact.html')


def faq(request):
    """FAQ page"""
    return render(request, 'events/faq.html')


def language_debug(request):
    """Language debug page"""
    return render(request, 'events/language_debug.html')


# API placeholder functions
def generate_event_description(request):
    """Generate event description using AI"""
    return JsonResponse({'success': True})


def generate_invitation_design(request):
    """Generate invitation design using AI"""
    return JsonResponse({'success': True})


def send_feedback(request):
    """Send feedback"""
    return JsonResponse({'success': True})


def get_ai_credits(request):
    """Get AI credits"""
    return JsonResponse({'credits': 0})


def edit_invitation_text(request, event_name):
    """Edit invitation text"""
    return JsonResponse({'success': True})


def edit_invitation_button(request, event_name):
    """Edit invitation button"""
    return JsonResponse({'success': True})


def get_invitation_texts(request, event_name):
    """Get invitation texts"""
    return JsonResponse({'texts': []})


def edit_invitation_image(request, event_name):
    """Edit invitation image"""
    return JsonResponse({'success': True})


def get_invitation_image(request, event_name, element_id):
    """Get invitation image"""
    return JsonResponse({'image': ''})


def update_invitation_design(request, event_slug):
    """Update invitation design"""
    return JsonResponse({'success': True})


def remove_background(request):
    """Remove background from image"""
    return JsonResponse({'success': True})


def generate_image(request):
    """Generate image using AI"""
    return JsonResponse({'success': True})


def generate_logo(request):
    """Generate logo using AI"""
    return JsonResponse({'success': True})


def convert_pdf(request):
    """Convert PDF to image"""
    return JsonResponse({'success': True})


def generate_qr(request):
    """Generate QR code"""
    return JsonResponse({'success': True})


def upscale_image(request):
    """Upscale image"""
    return JsonResponse({'success': True})


def edit_image(request):
    """Edit image"""
    return JsonResponse({'success': True})


def upload_cropped_image(request, event_name):
    """Upload cropped image"""
    return JsonResponse({'success': True})


def generate_video(request):
    """Generate video using AI"""
    return JsonResponse({'success': True})


def generate_video_description(request):
    """Generate video description"""
    return JsonResponse({'success': True})


def generate_image_ad(request):
    """Generate image ad"""
    return JsonResponse({'success': True})


def generate_video_ad(request):
    """Generate video ad"""
    return JsonResponse({'success': True})


def generate_ad_description(request):
    """Generate ad description"""
    return JsonResponse({'success': True})


def text_to_speech(request):
    """Text to speech"""
    return JsonResponse({'success': True})


def daily_spin_status(request):
    """Daily spin status"""
    return JsonResponse({'can_spin': False})


def notification_center(request):
    """Notification center"""
    return render(request, 'events/notification_center.html')


def mark_notification_read(request, notification_id):
    """Mark notification as read"""
    return JsonResponse({'success': True})


def mark_all_notifications_read(request):
    """Mark all notifications as read"""
    return JsonResponse({'success': True})


def get_notification_count(request):
    """Get notification count"""
    return JsonResponse({'count': 0})


def generate_ai_description(request):
    """Generate AI description"""
    return JsonResponse({'success': True})


def clear_unclaimed_events(request):
    """Clear unclaimed events"""
    return JsonResponse({'success': True})
