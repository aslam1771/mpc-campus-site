
from django.contrib import admin
from .models import ChatbotQA

from .models import (
    Department,
    Teacher,
    Batch,
    Student,
    Subject,
    Timetable,
    Attendance,
    AttendanceRecord,
)

admin.site.register(Department)
admin.site.register(Teacher)
admin.site.register(Batch)
admin.site.register(Student)
admin.site.register(Subject)
admin.site.register(Timetable)
admin.site.register(Attendance)
admin.site.register(AttendanceRecord)

@admin.register(ChatbotQA)
class ChatbotQAAdmin(admin.ModelAdmin):
    list_display = ('question', 'keywords', 'required_keywords')
    search_fields = ('question', 'keywords', 'required_keywords')