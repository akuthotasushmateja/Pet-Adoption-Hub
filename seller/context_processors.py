from .models import AdoptionRequest

def unread_adoption_requests(request):
    if request.user.is_authenticated:
        count = AdoptionRequest.objects.filter(user=request.user, is_read=False).count()
        return {'unread_count': count}
    return {'unread_count': 0}
