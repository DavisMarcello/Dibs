# Placeholder auth views
from django.http import JsonResponse

def social_login_debug():
    """Social login debug"""
    return JsonResponse({'success': True})
