from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Queue, Ticket, UserProfile
from .forms import SignUpForm
import qrcode
import io
import uuid
import hashlib


def landing_page(request):
    """Landing page - simple form to create a queue"""
    # Redirect authenticated users to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'antrian/landing.html')


@login_required
def dashboard(request):
    """Dashboard page - shows all user's queues with management options"""
    queues = Queue.objects.filter(owner=request.user).order_by('-created_at')
    profile = getattr(request.user, 'profile', None)
    if not profile:
        profile = UserProfile.objects.create(user=request.user, subscription_tier='free')
    
    max_queues = profile.get_max_queues()
    is_unlimited = max_queues == float('inf')
    current_count = queues.count()
    can_create = profile.can_create_queue()
    
    # Calculate statistics
    total_tickets = Ticket.objects.filter(queue__owner=request.user).count()
    active_queues = queues.filter(last_issued_number__gt=0).count()
    
    # Add waiting count for each queue
    queues_with_stats = []
    for queue in queues:
        waiting = max(0, queue.last_issued_number - queue.current_number) if queue.last_issued_number > queue.current_number else 0
        queues_with_stats.append({
            'queue': queue,
            'waiting': waiting,
        })
    
    context = {
        'queues_with_stats': queues_with_stats,
        'queues': queues,  # Keep for backward compatibility
        'profile': profile,
        'max_queues': max_queues if not is_unlimited else None,
        'is_unlimited': is_unlimited,
        'current_count': current_count,
        'can_create': can_create,
        'total_tickets': total_tickets,
        'active_queues': active_queues,
    }
    return render(request, 'antrian/dashboard.html', context)


def signup(request):
    """User signup view - auto-approved, no email verification"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                # Create user profile with free tier
                UserProfile.objects.get_or_create(
                    user=user,
                    defaults={'subscription_tier': 'free'}
                )
                # Auto-login the user
                login(request, user)
                messages.success(request, 'Akun berhasil dibuat! Selamat datang di Dibs.')
                return redirect('dashboard')
            except Exception as e:
                messages.error(request, f'Terjadi kesalahan: {str(e)}')
        else:
            # Show form errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = SignUpForm()
    
    return render(request, 'antrian/signup.html', {'form': form})


def login_view(request):
    """Simple login view"""
    from django.contrib.auth import authenticate
    if request.user.is_authenticated:
        return redirect('landing')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Selamat datang kembali, {user.email}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Email atau password salah.')
    
    return render(request, 'antrian/login.html')


@login_required
def my_queues(request):
    """View user's queues"""
    queues = Queue.objects.filter(owner=request.user).order_by('-created_at')
    profile = getattr(request.user, 'profile', None)
    if not profile:
        profile = UserProfile.objects.create(user=request.user, subscription_tier='free')
    
    max_queues = profile.get_max_queues()
    is_unlimited = max_queues == float('inf')
    
    context = {
        'queues': queues,
        'profile': profile,
        'max_queues': max_queues if not is_unlimited else None,
        'is_unlimited': is_unlimited,
        'current_count': queues.count(),
    }
    return render(request, 'antrian/my_queues.html', context)


def create_queue(request):
    """Create a new queue"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        
        # Check queue limits for authenticated users
        if request.user.is_authenticated:
            profile = getattr(request.user, 'profile', None)
            if not profile:
                profile = UserProfile.objects.create(user=request.user, subscription_tier='free')
            
            if not profile.can_create_queue():
                max_queues = profile.get_max_queues()
                messages.error(
                    request,
                    f'Anda telah mencapai batas maksimal {max_queues} antrian untuk paket {profile.get_subscription_tier_display()}.'
                )
                return redirect('landing')
            
            queue = Queue.objects.create(name=name if name else None, owner=request.user)
        else:
            # Guest users can create one queue
            queue = Queue.objects.create(name=name if name else None)
        
        return redirect('queue_view', queue_id=queue.id)
    return redirect('landing')


def queue_view(request, queue_id):
    """Customer view - shows queue status and 'Ambil Dibs' button"""
    queue = get_object_or_404(Queue, id=queue_id)
    
    # Get customer's ticket number from localStorage (will be set via JS)
    customer_number = None
    
    # Calculate people ahead
    if queue.current_number > 0:
        people_ahead = max(0, queue.last_issued_number - queue.current_number)
    else:
        people_ahead = queue.last_issued_number
    
    # Check if queue has watermark (for free tier)
    has_watermark = queue.has_watermark()
    
    context = {
        'queue': queue,
        'customer_number': customer_number,
        'people_ahead': people_ahead,
        'has_watermark': has_watermark,
    }
    return render(request, 'antrian/queue_view.html', context)


def staff_view(request, queue_id):
    """Staff view - simple interface to call next number"""
    queue = get_object_or_404(Queue, id=queue_id)
    
    next_number = queue.current_number + 1 if queue.current_number < queue.last_issued_number else None
    
    context = {
        'queue': queue,
        'next_number': next_number,
    }
    return render(request, 'antrian/staff_view.html', context)


@csrf_exempt
def queue_status_api(request, queue_id):
    """API endpoint to get current queue status"""
    queue = get_object_or_404(Queue, id=queue_id)
    
    return JsonResponse({
        'current_number': queue.current_number,
        'last_issued_number': queue.last_issued_number,
        'queue_name': queue.name or '',
    })


@csrf_exempt
def ambil_dibs_api(request, queue_id):
    """API endpoint for customer to get a ticket"""
    queue = get_object_or_404(Queue, id=queue_id)
    
    # Get device ID from request (for preventing duplicates)
    device_id = request.POST.get('device_id') or request.GET.get('device_id')
    if not device_id:
        # Generate device ID from IP and user agent
        ip = request.META.get('REMOTE_ADDR', '')
        ua = request.META.get('HTTP_USER_AGENT', '')
        device_id = hashlib.md5(f"{ip}{ua}".encode()).hexdigest()
    
    # Check if this device already has a ticket (simple cooldown)
    existing_ticket = Ticket.objects.filter(queue=queue, device_id=device_id).first()
    if existing_ticket:
        return JsonResponse({
            'success': True,
            'number': existing_ticket.number,
            'message': 'Anda sudah memiliki nomor antrian'
        })
    
    # Issue new ticket
    queue.last_issued_number += 1
    new_number = queue.last_issued_number
    queue.save()
    
    ticket = Ticket.objects.create(
        queue=queue,
        number=new_number,
        device_id=device_id
    )
    
    return JsonResponse({
        'success': True,
        'number': new_number,
        'message': f'Nomor antrian Anda: #{new_number}'
    })


@csrf_exempt
def next_number_api(request, queue_id):
    """API endpoint for staff to call next number"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    queue = get_object_or_404(Queue, id=queue_id)
    
    if queue.current_number < queue.last_issued_number:
        queue.current_number += 1
        queue.save()
        
        return JsonResponse({
            'success': True,
            'current_number': queue.current_number,
            'next_number': queue.current_number + 1 if queue.current_number < queue.last_issued_number else None
        })
    else:
        return JsonResponse({
            'success': False,
            'message': 'Tidak ada nomor antrian lagi'
        })


@csrf_exempt
def reset_queue_api(request, queue_id):
    """API endpoint to reset the queue"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    queue = get_object_or_404(Queue, id=queue_id)
    
    # Reset queue
    queue.current_number = 0
    queue.last_issued_number = 0
    queue.save()
    
    # Delete all tickets
    Ticket.objects.filter(queue=queue).delete()
    
    return JsonResponse({
        'success': True,
        'message': 'Antrian telah direset'
    })


def generate_qr_code(request, queue_id):
    """Generate QR code for the queue"""
    queue = get_object_or_404(Queue, id=queue_id)
    queue_url = request.build_absolute_uri(f'/q/{queue.id}/')
    
    # Generate QR code
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(queue_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save to bytes
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    response = HttpResponse(buffer.read(), content_type='image/png')
    response['Content-Disposition'] = f'attachment; filename="qr_{queue.id}.png"'
    return response

