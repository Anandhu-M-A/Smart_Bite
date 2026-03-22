def notifications_processor(request):
    if request.user.is_authenticated and not request.user.is_staff:
        unread = request.user.notifications.filter(is_read=False).exists()
    ...
    return {'unread_notifications': unread}