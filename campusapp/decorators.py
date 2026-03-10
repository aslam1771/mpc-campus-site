from django.http import HttpResponse
from .models import Batch


def tutor_required(view):
    def wrapper(request, batch_id, *args, **kwargs):
        teacher_id = request.session.get('teacher_id')
        if not Batch.objects.filter(id=batch_id, tutor_id=teacher_id).exists():
            return HttpResponse("Unauthorized", status=403)
        return view(request, batch_id, *args, **kwargs)
    return wrapper


def teacher_required(view):
    def wrapper(request, batch_id, *args, **kwargs):
        teacher_id = request.session.get('teacher_id')
        if not Batch.objects.filter(id=batch_id, teachers__id=teacher_id).exists():
            return HttpResponse("Unauthorized", status=403)
        return view(request, batch_id, *args, **kwargs)
    return wrapper
