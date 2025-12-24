"""
Validators for DIBS events app
"""

def get_reserved_rule_names():
    """Get list of reserved names that cannot be used as event slugs"""
    return [
        'admin', 'api', 'accounts', 'auth', 'login', 'logout', 'signup', 'register',
        'profile', 'settings', 'premium', 'upgrade', 'payment', 'billing',
        'themes', 'explore', 'events', 'my-events', 'create', 'edit', 'delete',
        'terms', 'privacy', 'contact', 'faq', 'help', 'support', 'about',
        'home', 'landing', 'index', 'main', 'dashboard', 'panel',
        'static', 'media', 'uploads', 'files', 'images', 'css', 'js',
        'robots', 'sitemap', 'favicon', 'apple-touch-icon',
        'en', 'id', 'language', 'locale', 'i18n', 'translation',
        'test', 'debug', 'dev', 'development', 'staging', 'production',
        'www', 'mail', 'email', 'smtp', 'pop', 'imap',
        'ftp', 'ssh', 'telnet', 'dns', 'http', 'https',
        'blog', 'news', 'articles', 'posts', 'comments',
        'shop', 'store', 'cart', 'checkout', 'order', 'product',
        'user', 'users', 'member', 'members', 'guest', 'guests',
        'event', 'events', 'invitation', 'invitations', 'rsvp', 'rsvps',
        'wedding', 'birthday', 'party', 'celebration', 'anniversary',
        'corporate', 'business', 'meeting', 'conference', 'seminar',
        'graduation', 'farewell', 'welcome', 'goodbye',
        'christmas', 'new-year', 'easter', 'holiday', 'festival',
        'dibs', 'quickstore', 'reserved', 'system', 'internal'
    ]
