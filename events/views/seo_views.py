# Placeholder SEO views
from django.http import HttpResponse

def sitemap_xml():
    """Sitemap XML"""
    return HttpResponse("<?xml version='1.0' encoding='UTF-8'?><urlset></urlset>", content_type='application/xml')

def robots_txt():
    """Robots.txt"""
    return HttpResponse("User-agent: *\nDisallow: /admin/\nDisallow: /api/", content_type='text/plain')
