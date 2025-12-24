from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

from .models import Event, RSVP, Guestbook


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label=_('Email'))
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'name', 'description', 'event_type', 'event_date', 
            'venue', 'venue_address', 'google_maps_link', 
            'dress_code', 'contact_number', 'event_image',
            'is_public', 'rsvp_enabled', 'max_guests'
        ]
        widgets = {
            'event_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'venue_address': forms.Textarea(attrs={'rows': 3}),
        }


class RSVPForm(forms.ModelForm):
    class Meta:
        model = RSVP
        fields = [
            'guest_name', 'guest_email', 'guest_phone', 
            'response', 'number_of_guests', 'message'
        ]
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
        }


class GuestbookForm(forms.ModelForm):
    class Meta:
        model = Guestbook
        fields = ['guest_name', 'guest_email', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }
