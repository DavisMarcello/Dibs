from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import uuid


class UserProfile(models.Model):
    """User profile to track subscription tier"""
    SUBSCRIPTION_CHOICES = [
        ('free', 'Free'),
        ('basic', 'Basic'),
        ('premium', 'Premium'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    subscription_tier = models.CharField(
        max_length=20,
        choices=SUBSCRIPTION_CHOICES,
        default='free',
        help_text="Tingkat langganan pengguna"
    )
    subscription_expires_at = models.DateTimeField(null=True, blank=True, help_text="Kapan langganan berakhir")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.email} - {self.get_subscription_tier_display()}"
    
    def get_max_queues(self):
        """Get maximum number of queues allowed for this subscription tier"""
        if self.subscription_tier == 'premium':
            return float('inf')  # Unlimited
        elif self.subscription_tier == 'basic':
            return 50
        else:  # free
            return 10
    
    def has_watermark(self):
        """Check if user's queues should have watermark"""
        return self.subscription_tier == 'free'
    
    def can_create_queue(self):
        """Check if user can create another queue"""
        max_queues = self.get_max_queues()
        if max_queues == float('inf'):
            return True
        current_count = Queue.objects.filter(owner=self.user).count()
        return current_count < max_queues


class Queue(models.Model):
    """Simple queue model - one queue per URL"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='queues', null=True, blank=True, help_text="Pemilik antrian (null untuk guest)")
    name = models.CharField(max_length=200, blank=True, null=True, help_text="Nama antrian (opsional)")
    current_number = models.IntegerField(default=0, help_text="Nomor yang sedang dilayani")
    last_issued_number = models.IntegerField(default=0, help_text="Nomor terakhir yang dikeluarkan")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name or f"Antrian {self.id}"
    
    def get_queue_url(self, request):
        """Get the full queue URL"""
        return request.build_absolute_uri(f'/q/{self.id}/')
    
    def has_watermark(self):
        """Check if this queue should show watermark"""
        if not self.owner:
            return True  # Guest queues have watermark
        if hasattr(self.owner, 'profile'):
            return self.owner.profile.has_watermark()
        return True  # Default to watermark if no profile


class Ticket(models.Model):
    """Ticket model - one ticket per customer"""
    queue = models.ForeignKey(Queue, on_delete=models.CASCADE, related_name='tickets')
    number = models.IntegerField(help_text="Nomor antrian")
    created_at = models.DateTimeField(auto_now_add=True)
    device_id = models.CharField(max_length=200, blank=True, null=True, help_text="ID perangkat untuk mencegah duplikasi")
    
    class Meta:
        ordering = ['number']
        unique_together = [['queue', 'number']]
    
    def __str__(self):
        return f"Tiket #{self.number} - {self.queue}"

