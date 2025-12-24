from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Event, RSVP, UserProfile


class EventModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.event = Event.objects.create(
            name='Test Event',
            description='Test Description',
            owner=self.user,
            event_type='birthday'
        )
    
    def test_event_creation(self):
        self.assertEqual(self.event.name, 'Test Event')
        self.assertEqual(self.event.owner, self.user)
        self.assertEqual(self.event.event_type, 'birthday')
    
    def test_event_slug_generation(self):
        self.assertTrue(self.event.slug)
        self.assertEqual(self.event.slug, 'test-event')
    
    def test_event_url(self):
        url = self.event.get_absolute_url()
        self.assertIn('event', url)
        self.assertIn(self.event.slug, url)


class RSVPModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.event = Event.objects.create(
            name='Test Event',
            description='Test Description',
            owner=self.user,
            event_type='birthday',
            rsvp_enabled=True
        )
        self.rsvp = RSVP.objects.create(
            event=self.event,
            guest_name='John Doe',
            guest_email='john@example.com',
            response='yes',
            number_of_guests=2
        )
    
    def test_rsvp_creation(self):
        self.assertEqual(self.rsvp.guest_name, 'John Doe')
        self.assertEqual(self.rsvp.response, 'yes')
        self.assertEqual(self.rsvp.number_of_guests, 2)
    
    def test_event_rsvp_count(self):
        self.assertEqual(self.event.get_rsvp_count(), 1)


class UserProfileTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_user_profile_creation(self):
        profile = self.user.event_profile
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.user_tier, 'free')
    
    def test_user_tier_methods(self):
        self.assertTrue(self.user.is_free_user())
        self.assertFalse(self.user.is_premium_user())
        self.assertEqual(self.user.get_user_tier(), 'free')
