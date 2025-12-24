from django.http import HttpResponse
from django.conf import settings


class MaintenanceModeMiddleware:
    """Simple maintenance mode middleware"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if maintenance mode is enabled
        if getattr(settings, 'MAINTENANCE_MODE', False):
            return HttpResponse(
                '<h1>Site Under Maintenance</h1><p>We are currently performing maintenance. Please check back later.</p>',
                status=503
            )
        
        response = self.get_response(request)
        return response
