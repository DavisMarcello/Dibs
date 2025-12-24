# Placeholder API views
from django.http import JsonResponse

def api_views():
    """API views placeholder"""
    pass

def claim_event_api():
    """Claim event API"""
    return JsonResponse({'success': True})

def create_recurring():
    """Create recurring payment"""
    return JsonResponse({'success': True})

def xendit_webhook():
    """Xendit webhook handler"""
    return JsonResponse({'success': True})

def get_event_data_json():
    """Get event data as JSON"""
    return JsonResponse({'data': {}})

def update_event_layout():
    """Update event layout"""
    return JsonResponse({'success': True})

def add_segment_to_event():
    """Add segment to event"""
    return JsonResponse({'success': True})

def remove_segment_from_event():
    """Remove segment from event"""
    return JsonResponse({'success': True})

def move_segment_in_event():
    """Move segment in event"""
    return JsonResponse({'success': True})

def update_button_api():
    """Update button API"""
    return JsonResponse({'success': True})

def update_text_api():
    """Update text API"""
    return JsonResponse({'success': True})

def update_text_structured_api():
    """Update text structured API"""
    return JsonResponse({'success': True})

def debug_event_design():
    """Debug event design"""
    return JsonResponse({'success': True})

def search_cities_api():
    """Search cities API"""
    return JsonResponse({'cities': []})
