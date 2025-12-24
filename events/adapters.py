from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class CustomAccountAdapter(DefaultAccountAdapter):
    """Custom account adapter for DIBS"""
    
    def get_login_redirect_url(self, request):
        """Redirect to my events page after login"""
        return '/events/my-events/'


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """Custom social account adapter for DIBS"""
    
    def get_connect_redirect_url(self, request, socialaccount):
        """Redirect to my events page after social login"""
        return '/events/my-events/'
