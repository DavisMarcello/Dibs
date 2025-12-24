from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email Anda'
        })
    )
    
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'id': 'id_password1'
        }),
        help_text='Password harus minimal 8 karakter'
    )
    
    password2 = forms.CharField(
        label='Konfirmasi Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Konfirmasi Password',
            'id': 'id_password2'
        }),
        help_text='Masukkan password yang sama untuk verifikasi'
    )
    
    class Meta:
        model = User
        fields = ('email', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
    
    def clean_email(self):
        """Validate email and check if it's already used"""
        email = self.cleaned_data.get('email')
        if email:
            # Check if email is already used
            if User.objects.filter(email=email).exists():
                raise forms.ValidationError('Email ini sudah terdaftar. Silakan gunakan email lain atau masuk dengan akun yang sudah ada.')
            # Check if email is already used as username
            if User.objects.filter(username=email).exists():
                raise forms.ValidationError('Email ini sudah terdaftar. Silakan gunakan email lain atau masuk dengan akun yang sudah ada.')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data['email']
        user.email = email
        
        # Use email as username, but make it unique if needed
        base_username = email
        username = base_username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}_{counter}"
            counter += 1
        
        user.username = username
        user.is_active = True  # Auto-approve, no verification needed
        if commit:
            user.save()
        return user

