# Placeholder settings views
from django.http import JsonResponse

def settings_view():
    """Settings view"""
    return JsonResponse({'success': True})
