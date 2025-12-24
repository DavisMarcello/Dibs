from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='landing'), name='logout'),
    path('my-queues/', views.my_queues, name='my_queues'),
    path('create/', views.create_queue, name='create_queue'),
    path('q/<uuid:queue_id>/', views.queue_view, name='queue_view'),
    path('q/<uuid:queue_id>/staff/', views.staff_view, name='staff_view'),
    path('q/<uuid:queue_id>/qr/', views.generate_qr_code, name='generate_qr_code'),
    path('api/q/<uuid:queue_id>/status/', views.queue_status_api, name='queue_status_api'),
    path('api/q/<uuid:queue_id>/ambil-dibs/', views.ambil_dibs_api, name='ambil_dibs_api'),
    path('api/q/<uuid:queue_id>/next/', views.next_number_api, name='next_number_api'),
    path('api/q/<uuid:queue_id>/reset/', views.reset_queue_api, name='reset_queue_api'),
]

