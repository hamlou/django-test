"""
BloodConnect -- Notification Views
"""
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse

from .models import Notification


@login_required
def notifications_list(request):
    """Return notifications as JSON for AJAX or render page."""
    from django.shortcuts import render
    # Get unread count before slicing
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    # Get latest 30 notifications
    notifs = Notification.objects.filter(user=request.user).order_by('-created_at')[:30]
    return render(request, 'notifications/list.html', {
        'notifications': notifs,
        'unread_count': unread_count,
    })


@login_required
def mark_read(request, notif_id):
    """Mark a single notification as read."""
    notif = get_object_or_404(Notification, pk=notif_id, user=request.user)
    notif.is_read = True
    notif.save(update_fields=['is_read'])
    if notif.action_url:
        return redirect(notif.action_url)
    return redirect('notifications_list')


@login_required
def mark_all_read(request):
    """Mark all notifications as read."""
    if request.method == 'POST':
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        messages.success(request, 'Toutes les notifications ont ete marquees comme lues.')
    return redirect('notifications_list')


@login_required
def notifications_api(request):
    """API endpoint for navbar bell: returns unread count + latest 5."""
    notifs = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')[:5]
    data = {
        'unread_count': Notification.objects.filter(user=request.user, is_read=False).count(),
        'notifications': [
            {
                'id': n.id,
                'type': n.type,
                'title': n.title,
                'message': n.message[:100],
                'action_url': n.action_url,
                'created_at': n.created_at.strftime('%d/%m %H:%M'),
            }
            for n in notifs
        ],
    }
    return JsonResponse(data)
