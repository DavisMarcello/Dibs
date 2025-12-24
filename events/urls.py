from django.urls import path

from . import views
from .views import anonymous_views, api_views, premium_views
from .views.theme import themes_list, theme_detail, use_theme, api_user_themes
from .views.settings_views import settings_view
from .views.auth.social_views import social_login_debug
from .views.seo_views import sitemap_xml, robots_txt

app_name = 'events'

urlpatterns = [
    # Guest login
    path('guest-login/', views.guest_login, name='guest_login'),
    
    # API endpoints
    path('api/generate-event-description/', views.generate_event_description, name='generate_description'),
    path('api/generate-invitation/', views.generate_invitation_design, name='generate_invitation'),
    path('api/invitation-design/', views.generate_invitation_design, name='generate_invitation_design'),
    path('api/send-feedback/', views.send_feedback, name='send_feedback'),
    path('api/ai-credits/', views.get_ai_credits, name='get_ai_credits'),
    path('api/payment/callback/', premium_views.payment_callback, name='payment_callback'),
    path('api/event/<str:event_name>/edit-text/', views.edit_invitation_text, name='edit_invitation_text'),
    path('api/event/<str:event_name>/edit-button/', views.edit_invitation_button, name='edit_invitation_button'),
    path('api/event/<str:event_name>/get-texts/', views.get_invitation_texts, name='get_invitation_texts'),
    path('api/event/<str:event_name>/edit-image/', views.edit_invitation_image, name='edit_invitation_image'),
    path('api/event/<str:event_name>/get-saved-image/<str:element_id>/', views.get_invitation_image, name='get_invitation_image'),
    path('api/event/<str:event_slug>/update-design/', views.update_invitation_design, name='update_invitation_design'),
    path('api/event/<str:event_name>/data/', api_views.get_event_data_json, name='get_event_data_json'),
    path('api/event/<str:event_name>/update-layout/', api_views.update_event_layout, name='update_event_layout'),
    path('api/event/<str:event_name>/add-segment/', api_views.add_segment_to_event, name='add_segment_to_event'),
    path('api/event/<str:event_name>/remove-segment/', api_views.remove_segment_from_event, name='remove_segment_from_event'),
    path('api/event/<str:event_name>/move-segment/', api_views.move_segment_in_event, name='move_segment_in_event'),
    path('api/event/<str:event_name>/update-button/', api_views.update_button_api, name='update_button_api'),
    path('api/event/<str:event_name>/update-text/', api_views.update_text_api, name='update_text_api'),
    path('api/event/<str:event_name>/update-text-structured/', api_views.update_text_structured_api, name='update_text_structured_api'),
    path('api/event/<str:event_name>/debug/', api_views.debug_event_design, name='debug_event_design'),
    path('api/cities/search/', api_views.search_cities_api, name='search_cities_api'),
    path('api/event/<str:event_name>/rsvp/', views.submit_rsvp, name='submit_rsvp'),
    path('api/event/<str:event_name>/guestbook/', views.submit_guestbook, name='submit_guestbook'),
    path('api/ai-description/', views.generate_ai_description, name='generate_ai_description'),
    path('api/ai-design/', views.generate_invitation_design, name='generate_invitation_design'),
    path('api/user-themes/', api_user_themes, name='api_user_themes'),
    path('api/event/remove-background/', views.remove_background, name='remove_background'),
    path('api/event/generate-image/', views.generate_image, name='generate_image'),
    path('api/event/generate-logo/', views.generate_logo, name='generate_logo'),
    path('api/event/convert-pdf/', views.convert_pdf, name='convert_pdf'),
    path('api/event/generate-qr/', views.generate_qr, name='generate_qr'),
    path('api/event/upscale-image/', views.upscale_image, name='upscale_image'),
    path('api/event/edit-image/', views.edit_image, name='edit_image'),
    path('api/event/<str:event_name>/upload-image/', views.upload_cropped_image, name='upload_cropped_image'),
    path('api/event/generate-video/', views.generate_video, name='generate_video'),
    path('api/event/generate-video-description/', views.generate_video_description, name='generate_video_description'),
    path('api/event/generate-image-ad/', views.generate_image_ad, name='generate_image_ad'),
    path('api/event/generate-video-ad/', views.generate_video_ad, name='generate_video_ad'),
    path('api/event/generate-ad-description/', views.generate_ad_description, name='generate_ad_description'),
    path('api/text-to-speech/', views.text_to_speech, name='text_to_speech'),
    path('api/daily-spin/status/', views.daily_spin_status, name='daily_spin_status'),
    path('notification-center/', views.notification_center, name='notification_center'),
    path('api/notifications/mark-read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
    path('api/notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('api/notifications/count/', views.get_notification_count, name='get_notification_count'),
    path('api/social-login-debug/', social_login_debug, name='social_login_debug'),
    
    # SEO URLs
    path('sitemap.xml', sitemap_xml, name='sitemap_xml'),
    path('robots.txt', robots_txt, name='robots_txt'),
    
    # Regular patterns
    path('', views.landing_page, name='landing_page'),  # Landing page
    path('home/', views.home, name='home'),  # Event listing page
    path('my-events/', views.my_events, name='my_events'),
    path('event/create/', views.event_create, name='event_create'),
    path('event/create-anonymous/', anonymous_views.event_create_anonymous, name='event_create_anonymous'),
    path('event/<str:event_name>/', views.event_detail, name='event_detail'),
    path('event/<str:event_name>/edit/', views.event_edit, name='event_edit'),
    path('event/<str:event_name>/delete/', views.event_delete, name='event_delete'),
    path('event/<str:event_name>/invitation/', views.event_invitation, name='event_invitation'),
    path('event/<str:event_name>/rsvp/', views.event_rsvp, name='event_rsvp'),
    path('event/<str:event_name>/guestbook/', views.event_guestbook, name='event_guestbook'),
    path('event/<str:event_name>/photos/', views.event_photos, name='event_photos'),
    path('event/<str:event_name>/photos/add/', views.event_photo_add, name='event_photo_add'),
    path('event/<str:event_name>/photos/<int:photo_id>/delete/', views.event_photo_delete, name='event_photo_delete'),
    path('event/<str:event_name>/qr/', views.generate_event_qr, name='generate_event_qr'),
    path('event/<str:event_name>/change-name/', views.change_event_display_name, name='change_event_display_name'),
    path('event/<str:event_name>/like/', views.event_like, name='event_like'),
    path('event/<str:event_name>/follow/', views.event_follow, name='event_follow'),
    
    # Event Management
    path('event/<str:event_name>/edit/', views.event_edit, name='event_edit'),
    path('event/<str:event_name>/delete/', views.event_delete, name='event_delete'),
    path('my-events/', views.my_events, name='my_events'),
    path('report-event/', views.report_event, name='report_event'),
    path('profile/', views.profile, name='profile'),
    path('settings/', settings_view, name='settings'),
    path('dibs-magic/', views.dibs_magic, name='dibs_magic'),
    path('daily-spin/', views.daily_spin, name='daily_spin'),
    
    # Credits
    path('purchase-credits/', views.purchase_credits, name='purchase_credits'),
    
    # Premium
    path('premium/', premium_views.premium_dashboard, name='premium_dashboard'),
    path('premium/upgrade/', premium_views.premium_upgrade, name='premium_upgrade'),
    path('premium/payment/create/', premium_views.create_payment, name='create_payment'),
    path('premium/payment/<uuid:payment_id>/status/', premium_views.payment_status, name='payment_status'),
    path('premium/payment/<uuid:payment_id>/instructions/', premium_views.manual_payment_instructions, name='manual_payment_instructions'),
    path('premium/payment/<uuid:payment_id>/invoice/', premium_views.payment_invoice, name='payment_invoice'),
    path('premium/success/', premium_views.payment_success, name='payment_success'),
    path('premium/failed/', premium_views.payment_failed, name='payment_failed'),
    
    # Legal pages
    path('terms/', views.terms, name='terms'),
    path('privacy/', views.privacy, name='privacy'),
    path('contact/', views.contact, name='contact'),
    path('event/<str:event_name>/change-name/', views.change_event_display_name, name='change_event_display_name'),
    
    # Themes
    path('themes/', themes_list, name='themes_list'),
    path('themes/<str:theme_name>/', theme_detail, name='theme_detail'),
    path('themes/<str:theme_name>/preview/', theme_detail, name='theme_preview'),
    path('themes/<str:theme_name>/purchase/', theme_detail, name='purchase_theme'),
    path('themes/<str:theme_name>/use/', use_theme, name='use_theme'),
    path('event/<str:event_name>/like/', views.event_like, name='event_like'),
    path('faq/', views.faq, name='faq'),
    path('language-debug/', views.language_debug, name='language_debug'),
    
    # Explore Events (public gallery)
    path('explore-events/', views.explore_events, name='explore_events'),
    
    # Catch-all pattern for clean URLs - must be last
    # Exclude language prefixes (en, id) from being caught as event slugs
    path('<str:event_slug>/', views.clean_event_view, name='clean_event_view'),
]

urlpatterns += [
    path('api/claim-event', views.api_views.claim_event_api, name='api_claim_event'),
    path('api/clear-unclaimed-events', views.clear_unclaimed_events, name='clear_unclaimed_events'),
    path('api/create-recurring/', views.api_views.create_recurring, name='create_recurring'),
    path('api/xendit-webhook/', views.api_views.xendit_webhook, name='xendit_webhook'),
]
