from django.db import models

# Create your models here.
from django.db import models

class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name
class Teacher(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    qualification = models.CharField(max_length=150)
    experience = models.IntegerField()
    password = models.CharField(max_length=100)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    def __str__(self):
        return self.name
from django.db import models

class Batch(models.Model):
    batch_name = models.CharField(max_length=100)
    academic_year = models.CharField(max_length=20)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    tutor = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name='tutor_batches'
    )
    teachers = models.ManyToManyField(
        Teacher,
        related_name='batch_teachers'
    )

    def __str__(self):
        return f"{self.batch_name} ({self.academic_year})"
from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    roll_no = models.CharField(max_length=20, blank=True, null=True)
    batch = models.ForeignKey('Batch', on_delete=models.CASCADE)
    status = models.CharField(max_length=20, default='Pending')  # Pending / Approved / Rejected
    FEE_CATEGORY = [
    ('Merit', 'Merit'),
    ('Management', 'Management'),
    ]

    fee_category = models.CharField(max_length=20, choices=FEE_CATEGORY, default='Merit',null=True,blank=True)

    def __str__(self):
        return self.name
class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    batch=models.ForeignKey(Batch, on_delete=models.CASCADE,blank=True, null=True)

    def __str__(self):
        return self.name
class Timetable(models.Model):
    DAYS = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]

    batch = models.ForeignKey(Batch, on_delete=models.CASCADE)
    day = models.CharField(max_length=10, choices=DAYS)
    period_number = models.IntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('batch', 'day', 'period_number')

    def __str__(self):
        return f"{self.batch} - {self.day} P{self.period_number}"
class Attendance(models.Model):
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE)
    date = models.DateField()
    marked_by = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    marked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('timetable', 'date')

    def __str__(self):
        return f"{self.timetable} - {self.date}"
class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    ]

    attendance = models.ForeignKey(
        Attendance,
        on_delete=models.CASCADE,
        related_name='records'
    )
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        unique_together = ('attendance', 'student')

    def __str__(self):
        return f"{self.student} - {self.status}"
# models.py

class InternalExam(models.Model):
    exam_name = models.CharField(max_length=100)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    total_marks = models.FloatField()
    min_marks = models.FloatField()
    published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.exam_name} - {self.subject.name}"


class InternalMark(models.Model):
    exam = models.ForeignKey(InternalExam, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    marks = models.FloatField()
    result = models.CharField(max_length=10)  # Pass / Fail


class TotalInternalScore(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    score = models.FloatField()
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    published = models.BooleanField(default=False)
    acknowledged = models.BooleanField(default=False)
from django.db import models
from django.db import models

class ChatbotQA(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()

    # Normal keywords
    keywords = models.CharField(
        max_length=255,
        help_text="Comma separated keywords"
    )

    # Mandatory context keywords
    required_keywords = models.CharField(
        max_length=255,
        blank=True,
        help_text="Mandatory keywords like arts, sports"
    )

    def __str__(self):
        return self.question
from django.db import models
from django.utils import timezone


class Placement(models.Model):
    TYPE_CHOICES = (
        ('Placement', 'Placement'),
        ('Internship', 'Internship'),
    )

    title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    location = models.CharField(max_length=200)
    stipend = models.CharField(max_length=100, blank=True, null=True)
    eligibility = models.TextField()
    description = models.TextField()
    apply_link = models.URLField(blank=True, null=True)
    last_date = models.DateField()
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} - {self.company_name}"
from django.db import models
from django.utils import timezone

class ActivityCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class StudentActivityPoint(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='activities')
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    category = models.ForeignKey(ActivityCategory, on_delete=models.SET_NULL, null=True)
    activity_date = models.DateField(default=timezone.now)
    points = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.student.name} - {self.title}"
from django.db import models
from django.utils import timezone

class LeaveRequest(models.Model):

    student = models.ForeignKey('Student', on_delete=models.CASCADE)
    batch = models.ForeignKey('Batch', on_delete=models.CASCADE)

    from_date = models.DateField()
    to_date = models.DateField()

    reason = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} Leave ({self.from_date} - {self.to_date})"

    @property
    def total_days(self):
        return (self.to_date - self.from_date).days + 1
class Notification(models.Model):

    teacher = models.ForeignKey('Teacher', on_delete=models.CASCADE)

    title = models.CharField(max_length=255)
    message = models.TextField()

    link = models.CharField(max_length=255, blank=True, null=True)

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.teacher.name}"
class Complaint(models.Model):
    batch = models.ForeignKey('Batch', on_delete=models.CASCADE)
    student = models.ForeignKey('Student', on_delete=models.CASCADE)

    title = models.CharField(max_length=200)
    description = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    is_seen = models.BooleanField(default=False)

    def __str__(self):
        return f"Complaint - {self.batch.batch_name}"
class AdminNotification(models.Model):

    NOTIFICATION_TYPES = [
        ('teacher', 'Teacher Registration'),
        ('complaint', 'Complaint'),
        ('leave', 'Leave Request'),
        ('batch', 'Batch Created'),
        ('general', 'General'),
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()

    notification_type = models.CharField(
        max_length=50,
        choices=NOTIFICATION_TYPES,
        default='general'
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    # Optional link to object (can be null)
    reference_id = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.notification_type}"
class BatchFee(models.Model):

    FEE_TYPE = [
        ('Merit', 'Merit'),
        ('Management', 'Management'),
    ]

    batch = models.ForeignKey('Batch', on_delete=models.CASCADE)
    fee_type = models.CharField(max_length=20, choices=FEE_TYPE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('batch', 'fee_type')

    def __str__(self):
        return f"{self.batch.batch_name} - {self.fee_type} - ₹{self.amount}"
class BatchFee(models.Model):

    FEE_TYPE = [
        ('Merit', 'Merit'),
        ('Management', 'Management'),
    ]

    batch = models.ForeignKey('Batch', on_delete=models.CASCADE,null=True, blank=True)
    fee_type = models.CharField(max_length=20, choices=FEE_TYPE,null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2,null=True, blank=True)
    fee_title = models.CharField(max_length=100,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    

    def __str__(self):
        return f"{self.batch.batch_name} - {self.fee_type} - ₹{self.amount}"
class StudentFee(models.Model):

    STATUS = [
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
    ]

    student = models.ForeignKey('Student', on_delete=models.CASCADE,null=True, blank=True)
    batch_fee = models.ForeignKey('BatchFee', on_delete=models.CASCADE,null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS, default='Pending',null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.name} - {self.batch_fee.fee_type} - {self.status}"
class Notification(models.Model):

    USER_TYPE = [
        ('Student', 'Student'),
        ('Teacher', 'Teacher'),
        ('Admin', 'Admin'),
    ]

    user_type = models.CharField(max_length=20, choices=USER_TYPE,null=True, blank=True)
    user_id = models.IntegerField(null=True, blank=True)

    message = models.TextField(null=True, blank=True)
    is_read = models.BooleanField(default=False,null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_type} - {self.message[:20]}"
class Parent(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE)
    parent_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.parent_name} - {self.student.name}"
