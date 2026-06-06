from .models import Notification

def notifications_processor(request):
    if request.user.is_authenticated:
        unread = request.user.notifications.filter(is_read=False)
        return {
            'unread_notifications': unread[:10],
            'unread_notifications_count': unread.count()
        }
    return {
        'unread_notifications': [],
        'unread_notifications_count': 0
    }
