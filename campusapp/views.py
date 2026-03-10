from urllib import request
from xml.parsers.expat import errors
from django.shortcuts import render,redirect
from .import models
from django.contrib.auth import logout
from django.http import HttpResponse
from .models import Teacher, Department,Batch,TotalInternalScore,InternalMark,InternalExam,StudentActivityPoint,ActivityCategory,Complaint,AdminNotification
from .decorators import tutor_required, teacher_required
# Create your views here.
def index(request):
    return render(request,'index.html')


def teacher_logout(request):
    logout(request)
    return redirect('index')
#adminlogin
def adminsignin(request):
    if request.method=='POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if username=='Admin' and password=='Admin':
            return redirect('adminhome')
        return HttpResponse('Invalid username or password')
    return render(request,'adminsignin.html')
import re
from django.http import HttpResponse
from .models import Teacher, Department

import re
from django.shortcuts import render
from .models import Teacher, Department

def teacher_register(request):
    departments = Department.objects.all()

    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        department_id = request.POST.get('department')
        qualification = request.POST.get('qualification')
        experience = request.POST.get('experience')
        password = request.POST.get('password')

        # Email validation
        if Teacher.objects.filter(email=email).exists():
            return render(request, 'teacher_register.html', {
                'error': 'Email already registered',
                'departments': departments
            })

        # Password validation
        if len(password) < 8:
            error = "Password must be at least 8 characters"
        elif not re.search(r"\d", password):
            error = "Password must contain at least one number"
        elif not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            error = "Password must contain at least one special character"
        else:
            error = None

        if error:
            return render(request, 'teacher_register.html', {
                'error': error,
                'departments': departments
            })

        department = Department.objects.get(id=department_id)

        Teacher.objects.create(
            name=name,
            email=email,
            phone=phone,
            department=department,
            qualification=qualification,
            experience=experience,
            password=password,
            status='Pending'
        )

        # ✅ Success message
        return render(request, 'teacher_register.html', {
        'success_popup': True,
        'departments': departments
        })

    return render(request, 'teacher_register.html', {
        'departments': departments
    })
from .models import Teacher, Batch

def teacher_login(request):
    error = None

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            teacher = Teacher.objects.get(email=email, password=password)
        except Teacher.DoesNotExist:
            error = "Invalid email or password"
        else:
            if teacher.status != 'Approved':
                error = "Your account is not approved by admin yet"
            else:
                request.session['teacher_id'] = teacher.id

                # ✅ ONE dashboard for all teachers
                return redirect('teacher_dashboard')

    return render(request, 'teacher_login.html', {'error': error})

# def teacher_dashboard(request):
#     if 'teacher_id' not in request.session:
#         return redirect('teacher_login')

#     teacher_id = request.session['teacher_id']

#     tutor_batches = Batch.objects.filter(tutor_id=teacher_id)
#     teaching_batches = Batch.objects.filter(
#         teachers__id=teacher_id
#     ).exclude(tutor_id=teacher_id)

#     return render(request, 'teacher_dashboard.html', {
#         'tutor_batches': tutor_batches,
#         'teaching_batches': teaching_batches
#     })
from django.db.models import Q
from .models import Batch, Notification

def teacher_dashboard(request):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher_id = request.session['teacher_id']

    # Batches where teacher is Tutor
    tutor_batches = Batch.objects.filter(tutor_id=teacher_id)

    # Batches where teacher teaches (including if also tutor)
    teaching_batches = Batch.objects.filter(
        teachers__id=teacher_id
    )

    # 🔔 Notifications for this teacher
    # notifications = Notification.objects.filter(
    #     teacher_id=teacher_id
    # ).order_by('-created_at')

    # unread_count = notifications.filter(is_read=False).count()

    return render(request, 'teacher_dashboard.html', {
        'tutor_batches': tutor_batches,
        'teaching_batches': teaching_batches,
        # 'notifications': notifications[:5],   # show latest 5
        # 'unread_count': unread_count
    })

from django.db.models import Q
from django.db.models import Q
from django.shortcuts import render
from .models import Student, Teacher, Parent, AdminNotification

def adminhome(request):

    # 🔔 Notification Count
    unread_count = AdminNotification.objects.filter(
        is_read=False
    ).count()

    recent_notifications = AdminNotification.objects.all().order_by('-created_at')[:5]

    # 👨‍🎓 Student Count (only Approved students)
    student_count = Student.objects.filter(status='Approved').count()

    # 👩‍🏫 Teacher Count (only Approved teachers)
    teacher_count = Teacher.objects.filter(status='Approved').count()

    # 👨‍👩‍👧 Parent Count
    parent_count = Parent.objects.count()

    return render(request, 'adminhome.html', {
        'unread_count': unread_count,
        'recent_notifications': recent_notifications,
        'student_count': student_count,
        'teacher_count': teacher_count,
        'parent_count': parent_count,
    })



def add_department(request):
    if request.method == "POST":
        name = request.POST.get('name')

        if Department.objects.filter(name=name).exists():
            return render(request, 'add_department.html', {
                'error': 'Department already exists'
            })

        Department.objects.create(name=name)
        return redirect('add_department')

    return render(request, 'add_department.html')
from django.shortcuts import render, redirect
from .models import Batch, Department, Teacher

def add_batch(request):
    departments = Department.objects.all()
    teachers = Teacher.objects.filter(status='Approved')

    if request.method == "POST":
        batch_name = request.POST.get('batch_name')
        academic_year = request.POST.get('academic_year')
        department_id = request.POST.get('department')
        tutor_id = request.POST.get('tutor')
        teacher_ids = request.POST.getlist('teachers')

        department = Department.objects.get(id=department_id)
        tutor = Teacher.objects.get(id=tutor_id)

        batch = Batch.objects.create(
            batch_name=batch_name,
            academic_year=academic_year,
            department=department,
            tutor=tutor
        )

        batch.teachers.set(teacher_ids)

        return redirect('add_batch')

    return render(request, 'add_batch.html', {
        'departments': departments,
        'teachers': teachers
    })

def admin_teacher_list(request):
    teachers = Teacher.objects.all()
    departments= Department.objects.all()
    pending_count = Teacher.objects.filter(status='pending').count()
    approved_count = Teacher.objects.filter(status='approved').count()
    rejected_count = Teacher.objects.filter(status='rejected').count()
    
    return render(request, 'admin_teacher_list.html', {
        'departments': departments,
        'teachers': teachers,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'total_count': teachers.count()
    })
def approve_teacher(request, teacher_id):
    teacher = Teacher.objects.get(id=teacher_id)
    teacher.status = 'Approved'
    teacher.save()
    return redirect('admin_teacher_list')
def reject_teacher(request, teacher_id):
    teacher = Teacher.objects.get(id=teacher_id)
    teacher.status = 'Rejected'
    teacher.save()
    return redirect('admin_teacher_list')


import re
from django.shortcuts import render, redirect
from .models import Student, Batch

def student_register(request):
    batches = Batch.objects.all()
    errors = {}

    if request.method == "POST":
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        roll_no = request.POST.get('roll_number')
        batch_id = request.POST.get('batch')
        fee_category= request.POST.get('fee_category')

        # 🔴 Name validation
        if not name:
            errors['name'] = "Name is required"
        elif len(name) < 3:
            errors['name'] = "Name must be at least 3 characters"

        # 🔴 Email validation
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not email:
            errors['email'] = "Email is required"
        elif not re.match(email_pattern, email):
            errors['email'] = "Enter a valid email address"
        elif Student.objects.filter(email=email).exists():
            errors['email'] = "Email already registered"

        # 🔴 Password validation
        if not password:
            errors['password'] = "Password is required"
        elif len(password) < 6:
            errors['password'] = "Password must be at least 6 characters"

        # 🔴 Batch validation
        if not batch_id:
            errors['batch'] = "Please select a batch"

        # ✅ If no errors → save student
        # ✅ If no errors → save student
        if not errors:
            student = Student.objects.create(
            name=name,
            email=email,
            password=password,
            roll_no=roll_no,
            batch_id=batch_id,
            status='Pending',
            fee_category=fee_category
            )

    # 🔔 Notify ONLY Batch Tutor
            batch = student.batch

            if batch.tutor:
                Notification.objects.create(
                user_type='Teacher',
                user_id=batch.tutor.id,
                message=f"New Student Registered: {student.name} ({student.roll_no}) in {batch.batch_name}"
            )

            return render(request, 'student_register.html', {
            'batches': batches,
            'success_popup': True
            })
    return render(request, 'student_register.html', {
        'batches': batches,
        'errors': errors,
        'values': request.POST
    })
def student_login(request):
    error = None

    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            student = Student.objects.get(email=email, password=password)
        except Student.DoesNotExist:
            error = "Invalid login"
        else:
            if student.status != 'Approved':
                error = "Your account is not approved yet"
            else:
                request.session['student_id'] = student.id
                return redirect('student_dashboard')

    return render(request, 'student_login.html', {'error': error})
def student_dashboard(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('student_login')

    student = Student.objects.get(id=student_id)

    return render(request, 'student_dashboard.html', {
        'student': student
    })
    
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Student

# 🔹 Student Profile View
def student_profile(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('student_login')

    student = Student.objects.get(id=student_id)

    return render(request, 'student_profile.html', {
        'student': student
    })


# 🔹 Edit Profile View
def edit_student_profile(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('student_login')

    student = Student.objects.get(id=student_id)

    if request.method == "POST":
        student.name = request.POST.get('name')
        student.email = request.POST.get('email')
        student.roll_no = request.POST.get('roll_no')
        student.fee_category = request.POST.get('fee_category')

        student.save()

        messages.success(request, "Profile Updated Successfully")
        return redirect('student_profile')

    return render(request, 'edit_student_profile.html', {
        'student': student
    })

from .decorators import tutor_required

@tutor_required
def manage_students(request, batch_id):
    students = Student.objects.filter(batch_id=batch_id)

    if request.method == "POST":
        student_id = request.POST.get('student_id')
        action = request.POST.get('action')

        student = Student.objects.get(id=student_id)

        if action == 'approve':
            student.status = 'Approved'
        elif action == 'reject':
            student.status = 'Rejected'

        student.save()

    return render(request, 'manage_students.html', {
        'students': students
    })
from django.shortcuts import render
from .models import Batch
def batch_list(request):
    batches = Batch.objects.select_related(
        'department', 'tutor'
    ).prefetch_related('teachers')

    departments = Department.objects.all()

    return render(request, 'batch_list.html', {
        'batches': batches,
        'departments': departments
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Batch, Department, Teacher


def edit_batch(request, batch_id):
    batch = get_object_or_404(Batch, id=batch_id)

    departments = Department.objects.all()
    teachers = Teacher.objects.filter(status='Approved')

    if request.method == "POST":
        batch_name = request.POST.get('batch_name')
        academic_year = request.POST.get('academic_year')
        department_id = request.POST.get('department')
        tutor_id = request.POST.get('tutor')
        teacher_ids = request.POST.getlist('teachers')

        # -------- Validation --------
        if not batch_name or not academic_year:
            messages.error(request, "Batch name and Academic year are required")
            return redirect('edit_batch', batch_id=batch.id)

        if not tutor_id:
            messages.error(request, "Tutor is required")
            return redirect('edit_batch', batch_id=batch.id)

        # -------- Update Batch --------
        batch.batch_name = batch_name
        batch.academic_year = academic_year
        batch.department = Department.objects.get(id=department_id)
        batch.tutor = Teacher.objects.get(id=tutor_id)
        batch.save()

        # Update teachers (add/remove automatically)
        batch.teachers.set(teacher_ids)

        messages.success(request, "Batch updated successfully")
        return redirect('batch_list')

    return render(request, 'edit_batch.html', {
        'batch': batch,
        'departments': departments,
        'teachers': teachers
    })
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Subject, Department
from django.http import JsonResponse
from .models import Batch

def get_batches_by_department(request):
    department_id = request.GET.get('department_id')
    batches = Batch.objects.filter(department_id=department_id)

    data = [
        {'id': batch.id, 'name': batch.batch_name}
        for batch in batches
    ]
    return JsonResponse(data, safe=False)

def add_subject(request):
    departments = Department.objects.all()

    if request.method == "POST":
        name = request.POST.get('name')
        code = request.POST.get('code')
        department_id = request.POST.get('department')
        batch_id = request.POST.get('batch')

        if not all([name, code, department_id, batch_id]):
            messages.error(request, "All fields are required")
            return redirect('add_subject')

        if Subject.objects.filter(code=code).exists():
            messages.error(request, "Subject code already exists")
            return redirect('add_subject')

        Subject.objects.create(
            name=name,
            code=code,
            department_id=department_id,
            batch_id=batch_id
        )

        messages.success(request, "Subject added successfully")
        return redirect('add_subject')

    return render(request, 'add_subject.html', {
        'departments': departments
    })

from .models import Timetable, Batch, Teacher, Subject
def get_subjects_teachers_by_batch(request):
    batch_id = request.GET.get('batch_id')

    subjects = Subject.objects.filter(batch_id=batch_id)
    teachers = Teacher.objects.all()   # ← changed here

    data = {
        'subjects': [
            {'id': s.id, 'name': s.name}
            for s in subjects
        ],
        'teachers': [
            {'id': t.id, 'name': t.name}
            for t in teachers
        ]
    }
    return JsonResponse(data)

def add_timetable(request):
    batches = Batch.objects.all()
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

    if request.method == "POST":
        batch_id = request.POST.get('batch')
        day = request.POST.get('day')
        period_number = request.POST.get('period_number')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        subject_id = request.POST.get('subject')
        teacher_id = request.POST.get('teacher')

        if Timetable.objects.filter(
            batch_id=batch_id,
            day=day,
            period_number=period_number
        ).exists():
            messages.error(request, "Timetable already exists for this period")
            return redirect('add_timetable')

        Timetable.objects.create(
            batch_id=batch_id,
            day=day,
            period_number=period_number,
            start_time=start_time,
            end_time=end_time,
            subject_id=subject_id,
            teacher_id=teacher_id
        )

        messages.success(request, "Timetable added successfully")
        return redirect('add_timetable')

    return render(request, 'add_timetable.html', {
        'batches': batches,
        'days': days
    })

from .models import Student, AttendanceRecord

from django.utils import timezone
from datetime import datetime
from .models import Timetable, Attendance

from django.utils import timezone

def teacher_attendance(request):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=request.session['teacher_id'])

    # ✅ Proper timezone-aware current time
    now = timezone.localtime().replace(second=0, microsecond=0).time()
    today = timezone.localtime().strftime('%A')
    today_date = timezone.localtime().date()

    current_class = Timetable.objects.filter(
        teacher=teacher,
        day=today,
        start_time__lte=now,
        end_time__gte=now
    ).order_by('start_time').first()

    attendance_done = False
    if current_class:
        attendance_done = Attendance.objects.filter(
            timetable=current_class,
            date=today_date
        ).exists()

    return render(request, 'teacher_attendance.html', {
        'current_class': current_class,
        'attendance_done': attendance_done
    })
def mark_attendance(request, timetable_id):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=request.session['teacher_id'])
    timetable = Timetable.objects.get(id=timetable_id)

    # security check
    if timetable.teacher != teacher:
        return HttpResponse("Unauthorized")

    today = datetime.today().date()

    # prevent duplicate
    if Attendance.objects.filter(timetable=timetable, date=today).exists():
        return HttpResponse("Attendance already marked")

    students = Student.objects.filter(batch=timetable.batch)

    if request.method == 'POST':
        attendance = Attendance.objects.create(
            timetable=timetable,
            date=today,
            marked_by=teacher
        )

        for student in students:
            status = request.POST.get(str(student.id), 'Present')
            AttendanceRecord.objects.create(
                attendance=attendance,
                student=student,
                status=status
            )

        return redirect('teacher_attendance')

    return render(request, 'mark_attendance.html', {
        'students': students,
        'timetable': timetable
    })
def student_attendance(request):
    if 'student_id' not in request.session:
        return redirect('student_login')

    student = Student.objects.get(id=request.session['student_id'])

    records = AttendanceRecord.objects.filter(
        student=student
    ).select_related(
        'attendance__timetable__subject'
    )

    return render(request, 'student_attendance.html', {
        'records': records
    })
from datetime import date
import calendar

def teacher_monthly_attendance(request):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=request.session['teacher_id'])

    batches = Batch.objects.filter(tutor=teacher) | Batch.objects.filter(teachers=teacher)
    subjects = Subject.objects.filter(timetable__teacher=teacher).distinct()

    batch_id = request.GET.get('batch')
    subject_id = request.GET.get('subject')
    month = int(request.GET.get('month', date.today().month))
    year = int(request.GET.get('year', date.today().year))

    report = []

    if batch_id and subject_id:
        batch = Batch.objects.get(id=batch_id)
        subject = Subject.objects.get(id=subject_id)

        start_date = date(year, month, 1)
        end_date = date(year, month, calendar.monthrange(year, month)[1])

        students = Student.objects.filter(batch=batch)

        total_classes = Attendance.objects.filter(
            timetable__batch=batch,
            timetable__subject=subject,
            timetable__teacher=teacher,
            date__range=(start_date, end_date)
        ).count()

        for student in students:
            present_count = AttendanceRecord.objects.filter(
                student=student,
                attendance__timetable__batch=batch,
                attendance__timetable__subject=subject,
                attendance__date__range=(start_date, end_date),
                status='Present'
            ).count()

            # ✅ calculate percentage FIRST
            percentage = 0
            if total_classes > 0:
                percentage = round((present_count / total_classes) * 100, 2)

            # ✅ then warning
            warning = percentage < 75

            report.append({
                'student': student.name,
                'present': present_count,
                'total': total_classes,
                'percentage': percentage,
                'warning': warning
            })

    return render(request, 'teacher_monthly_attendance.html', {
        'batches': batches,
        'subjects': subjects,
        'report': report,
        'month': month,
        'year': year
    })

from datetime import date
import calendar
from django.db.models import Count, Q
from django.shortcuts import render, redirect

def student_monthly_attendance(request):
    if 'student_id' not in request.session:
        return redirect('student_login')

    student = Student.objects.get(id=request.session['student_id'])

    # default: current month
    month = int(request.GET.get('month', date.today().month))
    year = int(request.GET.get('year', date.today().year))

    start_date = date(year, month, 1)
    end_date = date(year, month, calendar.monthrange(year, month)[1])

    # all attendance records of this student for the month
    records = AttendanceRecord.objects.filter(
        student=student,
        attendance__date__range=(start_date, end_date)
    ).select_related('attendance__timetable__subject')

    subject_data = {}

    for r in records:
        subject = r.attendance.timetable.subject

        if subject not in subject_data:
            subject_data[subject] = {
                'total': 0,
                'present': 0
            }

        subject_data[subject]['total'] += 1

        if r.status == 'Present':
            subject_data[subject]['present'] += 1

    # calculate percentage
    result = []
    for subject, data in subject_data.items():
        percentage = round((data['present'] / data['total']) * 100, 2)
        result.append({
            'subject': subject.name,
            'present': data['present'],
            'total': data['total'],
            'percentage': percentage
        })

    return render(request, 'student_monthly_attendance.html', {
        'result': result,
        'month': month,
        'year': year
    })
from openpyxl import Workbook
from django.http import HttpResponse
from datetime import date
import calendar

def export_attendance_excel(request):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=request.session['teacher_id'])

    batch_id = request.GET.get('batch')
    subject_id = request.GET.get('subject')
    month = int(request.GET.get('month'))
    year = int(request.GET.get('year'))

    batch = Batch.objects.get(id=batch_id)
    subject = Subject.objects.get(id=subject_id)

    start_date = date(year, month, 1)
    end_date = date(year, month, calendar.monthrange(year, month)[1])

    students = Student.objects.filter(batch=batch)

    total_classes = Attendance.objects.filter(
        timetable__batch=batch,
        timetable__subject=subject,
        timetable__teacher=teacher,
        date__range=(start_date, end_date)
    ).count()

    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance Report"

    ws.append(["Student Name", "Present", "Total Classes", "Percentage", "Status"])

    for student in students:
        present_count = AttendanceRecord.objects.filter(
            student=student,
            attendance__timetable__batch=batch,
            attendance__timetable__subject=subject,
            attendance__date__range=(start_date, end_date),
            status='Present'
        ).count()

        percentage = 0
        if total_classes > 0:
            percentage = round((present_count / total_classes) * 100, 2)

        status = "LOW" if percentage < 75 else "OK"

        ws.append([
            student.name,
            present_count,
            total_classes,
            percentage,
            status
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = (
        f'attachment; filename=Attendance_{batch.batch_name}_{subject.name}.xlsx'
    )

    wb.save(response)
    return response
from collections import defaultdict
from .models import Timetable, Teacher

def teacher_timetable(request):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=request.session['teacher_id'])

    timetable_entries = Timetable.objects.filter(
        teacher=teacher
    ).select_related('batch', 'subject').order_by('day', 'period_number')

    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

    timetable = defaultdict(dict)
    max_period = 0

    for entry in timetable_entries:
        timetable[entry.day][entry.period_number] = entry
        max_period = max(max_period, entry.period_number)

    periods = range(1, max_period + 1)

    return render(request, 'teacher_timetable.html', {
        'teacher': teacher,
        'timetable': timetable,
        'days': days,
        'periods': periods
    })
# views.py

from django.db.models import F
def teacher_subjects(request):
    teacher = Teacher.objects.get(id=request.session['teacher_id'])

    assignments = (
        Timetable.objects
        .filter(teacher=teacher)
        .values(
            'subject__id',
            'subject__name',
            'batch__id',
            'batch__batch_name'
        )
        .distinct()
    )

    return render(request, 'teacher_subjects.html', {
        'assignments': assignments
    })

def add_internal_exam(request, subject_id, batch_id):
    teacher = Teacher.objects.get(id=request.session['teacher_id'])
    subject = Subject.objects.get(id=subject_id)
    batch = Batch.objects.get(id=batch_id)

    students = Student.objects.filter(batch=batch)

    if request.method == 'POST':
        exam_name = request.POST.get('exam_name')
        total_marks = float(request.POST.get('total_marks'))
        min_marks = float(request.POST.get('min_marks'))

        exam = InternalExam.objects.create(
            exam_name=exam_name,
            subject=subject,
            batch=batch,
            teacher=teacher,
            total_marks=total_marks,
            min_marks=min_marks
        )

        for s in students:
            marks = float(request.POST.get(f'marks_{s.id}', 0))
            result = 'Pass' if marks >= min_marks else 'Fail'

            # Save marks
            InternalMark.objects.create(
                exam=exam,
                student=s,
                marks=marks,
                result=result
            )

            # ✅ Create notification for each student
            Notification.objects.create(
                user_type='Student',
                user_id=s.id,
                message=f"New Internal Exam '{exam_name}' marks added for {subject.name}. You scored {marks} marks."
            )

        return redirect('teacher_subjects')

    return render(request, 'add_internal_exam.html', {
        'subject': subject,
        'batch': batch,
        'students': students
    })

import openpyxl
from django.http import HttpResponse

def export_internal_excel(request, exam_id):
    exam = InternalExam.objects.get(id=exam_id)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(['Student', 'Marks', 'Result'])

    for m in InternalMark.objects.filter(exam=exam):
        ws.append([m.student.name, m.marks, m.result])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename={exam.exam_name}.xlsx'
    wb.save(response)
    return response
def add_total_internal(request, subject_id, batch_id):
    teacher = Teacher.objects.get(id=request.session['teacher_id'])
    subject = Subject.objects.get(id=subject_id)
    students = Student.objects.filter(batch_id=batch_id)

    if request.method == 'POST':
        for s in students:
            score = float(request.POST.get(f'score_{s.id}', 0))

            TotalInternalScore.objects.create(
                student=s,
                subject=subject,
                score=score,
                teacher=teacher,
                published=True
            )

            # ✅ Create Notification for Student
            Notification.objects.create(
                user_type='Student',
                user_id=s.id,
                message=f"Total Internal marks for {subject.name} published. Your score: {score}"
            )

        return redirect('teacher_subjects')

    return render(request, 'add_total_internal.html', {
        'students': students,
        'subject': subject
    })

def student_internal_results(request):
    student = Student.objects.get(id=request.session['student_id'])

    marks = InternalMark.objects.filter(
        student=student
    ).select_related('exam__subject')

    total_scores = TotalInternalScore.objects.filter(
        student=student,
        published=True
    )

    return render(request, 'student_results.html', {
        'marks': marks,
        'total_scores': total_scores
    })
def acknowledge_internal(request, score_id):
    score = TotalInternalScore.objects.get(id=score_id)
    score.acknowledged = True
    score.save()
    return redirect('student_internal_results')
from django.shortcuts import render, redirect
from .models import InternalExam, Teacher


def teacher_internal_exams(request):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher = Teacher.objects.get(id=request.session['teacher_id'])

    exams = InternalExam.objects.filter(
        teacher=teacher
    ).select_related(
        'subject', 'batch'
    ).order_by('-created_at')

    return render(request, 'teacher_internal_exams.html', {
        'exams': exams
    })
import json
import re
from django.http import JsonResponse
from django.shortcuts import render
from .models import ChatbotQA

REQUIRED_KEYWORD_WEIGHT = 3  # 🔥 weight factor

def chatbot(request):
    if request.method == 'GET':
        return render(request, 'chatbot.html')

    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get("message", "").lower()

        # Clean message
        user_message = re.sub(r'[^a-z0-9 ]', '', user_message)

        best_match = None
        best_score = 0

        for item in ChatbotQA.objects.all():
            keywords = [k.strip().lower() for k in item.keywords.split(",") if k.strip()]
            required = [r.strip().lower() for r in item.required_keywords.split(",") if r.strip()]

            # ❌ Required keywords MUST exist
            if any(r not in user_message for r in required):
                continue

            score = 0

            # Normal keyword match
            for k in keywords:
                if k in user_message:
                    score += 1

            # 🔥 Extra weight for required keywords
            score += len(required) * REQUIRED_KEYWORD_WEIGHT

            if score > best_score:
                best_score = score
                best_match = item

        if best_match and best_score >= 2:
            return JsonResponse({"response": best_match.answer})

        return JsonResponse({
            "response": "Sorry, I couldn't find a matching answer. Please ask a campus-related question."
        })
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Placement
from django.contrib import messages
from .models import Placement, Notification, Student

def add_placement(request):
    if request.method == 'POST':

        placement = Placement.objects.create(
            title=request.POST['title'],
            company_name=request.POST['company'],
            type=request.POST['type'],
            location=request.POST['location'],
            stipend=request.POST.get('stipend'),
            eligibility=request.POST['eligibility'],
            description=request.POST['description'],
            apply_link=request.POST.get('apply_link'),
            last_date=request.POST['last_date'],
            is_active='is_active' in request.POST
        )

        # ✅ Create notification for ALL students
        students = Student.objects.all()

        for student in students:
            Notification.objects.create(
                user_type='Student',
                user_id=student.id,
                message=f"New Placement: {placement.title} at {placement.company_name} added."
            )

        messages.success(request, "Placement added successfully & students notified")
        return redirect('admin_placements')

    return render(request, 'add_placement.html')

def admin_placements(request):
    today = timezone.now().date()

    Placement.objects.filter(last_date__lt=today).update(is_active=False)

    placements = Placement.objects.all().order_by('-created_at')
    return render(request, 'placements_list.html', {
        'placements': placements
    })

def edit_placement(request, pk):
    placement = get_object_or_404(Placement, id=pk)

    if request.method == 'POST':
        placement.title = request.POST['title']
        placement.company_name = request.POST['company_name']
        placement.type = request.POST['type']
        placement.location = request.POST['location']
        placement.stipend = request.POST.get('stipend')
        placement.eligibility = request.POST['eligibility']
        placement.description = request.POST['description']
        placement.apply_link = request.POST.get('apply_link')
        placement.last_date = request.POST['last_date']

        # ✅ is_active support
        placement.is_active = 'is_active' in request.POST

        placement.save()

        messages.success(request, "Placement updated successfully")
        return redirect('admin_placements')

    return render(request, 'edit_placement.html', {
        'placement': placement
    })


def delete_placement(request, pk):
    placement = get_object_or_404(Placement, id=pk)
    placement.delete()
    messages.success(request, "Placement deleted")
    return redirect('admin_placements')
from django.utils import timezone
from django.utils import timezone

def student_placements(request):
    today = timezone.now().date()

    # 🔴 Auto-expire outdated placements
    Placement.objects.filter(last_date__lt=today).update(is_active=False)

    # ✅ SHOW ONLY ACTIVE + NOT EXPIRED
    placements = Placement.objects.filter(
        is_active=True,
        last_date__gte=today
    ).order_by('-created_at')

    return render(request, 'student_placements.html', {
        'placements': placements
    })
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404

def tutor_students(request, batch_id):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    batch = get_object_or_404(Batch, id=batch_id)
    students = Student.objects.filter(batch=batch)

    return render(request, 'tutor_students.html', {
        'batch': batch,
        'students': students
    })
def add_activity_points(request, student_id):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    student = get_object_or_404(Student, id=student_id)
    categories = ActivityCategory.objects.all()

    activities = StudentActivityPoint.objects.filter(student=student)

    total_points = activities.aggregate(
        total=Sum('points')
    )['total'] or 0

    # 🔥 CATEGORY-WISE TOTAL
    category_totals = (
        activities
        .values('category__name')
        .annotate(total=Sum('points'))
        .order_by('category__name')
    )

    if request.method == 'POST':
        StudentActivityPoint.objects.create(
            student=student,
            batch=student.batch,
            title=request.POST['title'],
            category_id=request.POST['category'],
            activity_date=request.POST['activity_date'],
            points=request.POST['points']
        )
        return redirect('add_activity_points', student_id=student.id)

    return render(request, 'add_activity_points.html', {
        'student': student,
        'categories': categories,
        'activities': activities,
        'total_points': total_points,
        'category_totals': category_totals
    })
def student_activity_points(request):
    if 'student_id' not in request.session:
        return redirect('student_login')

    student = Student.objects.get(id=request.session['student_id'])
    activities = StudentActivityPoint.objects.filter(student=student)

    total_points = activities.aggregate(
        total=Sum('points')
    )['total'] or 0

    # 🔥 CATEGORY-WISE TOTAL
    category_totals = (
        activities
        .values('category__name')
        .annotate(total=Sum('points'))
        .order_by('category__name')
    )

    return render(request, 'student_activity_points.html', {
        'activities': activities,
        'total_points': total_points,
        'category_totals': category_totals
    })
from .models import ActivityCategory
from django.contrib import messages
from django.shortcuts import render, redirect

def activity_categories(request):
    categories = ActivityCategory.objects.all().order_by('name')
    return render(request, 'activity_categories.html', {
        'categories': categories
    })


def add_activity_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')

        if ActivityCategory.objects.filter(name__iexact=name).exists():
            messages.error(request, "Category already exists")
        else:
            ActivityCategory.objects.create(name=name)
            messages.success(request, "Category added successfully")

        return redirect('activity_categories')

    return render(request, 'add_activity_category.html')
from datetime import datetime
from django.contrib import messages
from django.utils import timezone

def apply_leave(request):
    if 'student_id' not in request.session:
        return redirect('student_login')

    student = Student.objects.get(id=request.session['student_id'])

    if request.method == "POST":
        from_date = request.POST.get('from_date')
        to_date = request.POST.get('to_date')
        reason = request.POST.get('reason')

        from_date = datetime.strptime(from_date, "%Y-%m-%d").date()
        to_date = datetime.strptime(to_date, "%Y-%m-%d").date()

        # ❌ Prevent past date
        if from_date < timezone.now().date():
            messages.error(request, "Past date leave not allowed")
            return redirect('apply_leave')

        # ❌ End date before start date
        if to_date < from_date:
            messages.error(request, "End date cannot be before start date")
            return redirect('apply_leave')

        leave = LeaveRequest.objects.create(
            student=student,
            batch=student.batch,
            from_date=from_date,
            to_date=to_date,
            reason=reason
        )

        # 🔔 Create Notification for Tutor
        tutor = student.batch.tutor   # Make sure Batch model has tutor field

        Notification.objects.create(
            user_type='Teacher',
            user_id=tutor.id,
            message=f"New leave request from {student.name} "
                    f"({from_date} to {to_date})"
        )

        messages.success(request, "Leave request submitted successfully")
        return redirect('student_leave_list')

    return render(request, 'apply_leave.html')
def tutor_leave_requests(request, batch_id):
    if 'teacher_id' not in request.session:
        return redirect('teacher_login')

    teacher_id = request.session['teacher_id']

    batch = Batch.objects.get(id=batch_id)

    # Only tutor can see
    if batch.tutor.id != teacher_id:
        return redirect('teacher_dashboard')

    leaves = LeaveRequest.objects.filter(batch=batch).order_by('-created_at')

    return render(request, 'tutor_leave_requests.html', {
        'batch': batch,
        'leaves': leaves
    })
def mark_notification_read(request, notification_id):
    notification = Notification.objects.get(id=notification_id)
    notification.is_read = True
    notification.save()

    if notification.link:
        return redirect(notification.link)

    return redirect('teacher_dashboard')
from django.shortcuts import render, redirect
from .models import LeaveRequest, Student
def student_leave_list(request):
    if 'student_id' not in request.session:
        return redirect('student_login')

    student = Student.objects.get(id=request.session['student_id'])

    leaves = LeaveRequest.objects.filter(
        student=student
    ).order_by('-created_at')   # ✅ FIXED

    return render(request, 'student_leave_list.html', {
        'leaves': leaves
    })
def apply_complaint(request):
    if 'student_id' not in request.session:
        return redirect('student_login')

    student = Student.objects.get(id=request.session['student_id'])

    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')

        complaint = Complaint.objects.create(
            batch=student.batch,
            student=student,
            title=title,
            description=description
        )

        # Create Admin Notification
        AdminNotification.objects.create(
        title="New Complaint",
        message=f"New complaint from {student.batch.batch_name}",
        notification_type='complaint',
        reference_id=complaint.id
        )


        return redirect('student_dashboard')

    return render(request, 'apply_complaint.html')
def admin_complaints(request):
    complaints = Complaint.objects.all().order_by('-created_at')

    return render(request, 'admin_complaints.html', {
        'complaints': complaints
    })
def admin_notifications(request):
    notifications = AdminNotification.objects.all().order_by('-created_at')

    notifications.update(is_read=True)

    return render(request, 'admin_notifications.html', {
        'notifications': notifications
    })
def admin_timetable_batches(request):
    batches = Batch.objects.all()

    return render(request, 'admin_timetable_batches.html', {
        'batches': batches
    })
from collections import defaultdict

def admin_batch_timetable(request, batch_id):
    batch = Batch.objects.get(id=batch_id)

    timetable = Timetable.objects.filter(
        batch=batch
    ).order_by('day', 'period_number')

    # Group by day
    grouped_timetable = defaultdict(list)
    for entry in timetable:
        grouped_timetable[entry.day].append(entry)

    return render(request, 'admin_batch_timetable.html', {
        'batch': batch,
        'grouped_timetable': dict(grouped_timetable)
    })
from django.shortcuts import render, redirect, get_object_or_404
from .models import Timetable

def edit_timetable(request, timetable_id):

    entry = get_object_or_404(Timetable, id=timetable_id)

    if request.method == "POST":
        entry.day = request.POST.get('day')
        entry.period_number = request.POST.get('period_number')
        entry.start_time = request.POST.get('start_time')
        entry.end_time = request.POST.get('end_time')
        entry.subject_id = request.POST.get('subject')
        entry.teacher_id = request.POST.get('teacher')
        entry.save()

        return redirect('admin_batch_timetable', batch_id=entry.batch.id)

    return render(request, 'edit_timetable.html', {
        'entry': entry,
        'days': Timetable.DAYS,
        'subjects': Subject.objects.all(),
        'teachers': Teacher.objects.all(),
    })
def delete_timetable(request, timetable_id):

    entry = get_object_or_404(Timetable, id=timetable_id)
    batch_id = entry.batch.id
    entry.delete()

    return redirect('admin_batch_timetable', batch_id=batch_id)
from collections import defaultdict
from django.shortcuts import render, redirect
from .models import Timetable, Student

def student_timetable(request):

    if 'student_id' not in request.session:
        return redirect('student_login')

    student = Student.objects.get(id=request.session['student_id'])
    batch = student.batch

    timetable = Timetable.objects.filter(
        batch=batch
    ).order_by('day', 'period_number')

    grouped_timetable = defaultdict(list)

    for entry in timetable:
        grouped_timetable[entry.day].append(entry)

    return render(request, 'student_timetable.html', {
        'batch': batch,
        'grouped_timetable': dict(grouped_timetable)
    })
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Batch, BatchFee, Student, StudentFee, Notification

def add_batch_fee(request):

    batches = Batch.objects.all()

    if request.method == "POST":

        batch_id = request.POST.get('batch')
        fee_type = request.POST.get('fee_type')
        amount = request.POST.get('amount')
        fee_title = request.POST.get('fee_title')


        if not batch_id or not fee_title or not fee_type or not amount:
            messages.error(request, "All fields are required.")
            return redirect('add_batch_fee')

        batch = get_object_or_404(Batch, id=batch_id)

        # Create or update batch fee
        batch_fee, created = BatchFee.objects.update_or_create(
        batch=batch,
        fee_type=fee_type,
        fee_title=fee_title,
        defaults={'amount': amount}
        )

        # Create fee entry for students of that category
        students = Student.objects.filter(
            batch=batch,
            fee_category=fee_type
        )

        for student in students:

            StudentFee.objects.get_or_create(
                student=student,
                batch_fee=batch_fee
            )

            # Notification
            Notification.objects.create(
                user_type='Student',
                user_id=student.id,
                message=f"New {fee_title} ({fee_type}) fee of ₹{amount} added for your batch."
            )

        messages.success(request, "Batch fee added successfully.")
        return redirect('add_batch_fee')

    return render(request, 'add_batch_fee.html', {'batches': batches})
def update_student_fee(request, fee_id):

    student_fee = get_object_or_404(StudentFee, id=fee_id)

    if request.method == "POST":

        new_status = request.POST.get('status')
        student_fee.status = new_status
        student_fee.save()

        # Notify student
        Notification.objects.create(
            user_type='Student',
            user_id=student_fee.student.id,
            message=f"Your fee status updated to {new_status}."
        )

        return redirect('admin_student_fees')

    return render(request, 'update_student_fee.html', {
        'student_fee': student_fee
    })
def student_fee_list(request):

    if 'student_id' not in request.session:
        return redirect('student_login')

    student = get_object_or_404(
        Student,
        id=request.session['student_id']
    )

    fees = StudentFee.objects.filter(
        student=student
    )

    return render(
        request,
        'student_fee_list.html',
        {
            'fees': fees
        }
    )
def student_notifications(request):

    if 'student_id' not in request.session:
        return redirect('student_login')

    notifications = Notification.objects.filter(
        user_type='Student',
        user_id=request.session['student_id']
    ).order_by('-created_at')

    return render(request, 'student_notifications.html', {
        'notifications': notifications
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import StudentFee, Notification
def admin_student_fees(request):

    fees = StudentFee.objects.select_related(
        'student',
        'student__batch',
        'batch_fee'
    ).order_by(
        'student__batch__batch_name',   # Sort by Batch
        'student__name',                # Then by Student
        'batch_fee__fee_type'           # Then by Fee Type
    )

    return render(
        request,
        'admin_student_fees.html',
        {
            'fees': fees
        }
    )
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Parent, Student


def parent_register(request):

    students = Student.objects.all()
    errors = {}
    values = {}

    if request.method == "POST":

        parent_name = request.POST.get("parent_name")
        phone = request.POST.get("phone")
        email = request.POST.get("email")
        password = request.POST.get("password")
        student_id = request.POST.get("student")

        values = request.POST

        # Validation
        if not parent_name:
            errors['parent_name'] = "Parent name is required"

        if not phone:
            errors['phone'] = "Phone is required"
        elif Parent.objects.filter(phone=phone).exists():
            errors['phone'] = "Phone already exists"

        if not email:
            errors['email'] = "Email is required"
        elif Parent.objects.filter(email=email).exists():
            errors['email'] = "Email already exists"

        if not password:
            errors['password'] = "Password is required"

        if not student_id:
            errors['student'] = "Please select student"
        else:
            student = Student.objects.get(id=student_id)
            if Parent.objects.filter(student=student).exists():
                errors['student'] = "Parent already registered for this student"

        if not errors:
            Parent.objects.create(
                parent_name=parent_name,
                phone=phone,
                email=email,
                password=password,
                student=student
            )

            return render(request, "parent_register.html", {
            "students": students,
            "success_popup": True
            })

    return render(request, "parent_register.html", {
        "students": students,
        "errors": errors,
        "values": values
    })
def parent_login(request):

    error = None

    if request.method == "POST":

        roll_no = request.POST.get("roll_no")
        phone = request.POST.get("phone")
        password = request.POST.get("password")

        try:
            student = Student.objects.get(roll_no=roll_no)
            parent = Parent.objects.get(student=student, phone=phone, password=password)

            request.session['parent_id'] = parent.id
            return redirect('parent_dashboard')

        except:
            error = "Invalid credentials"

    return render(request, "parent_login.html", {"error": error})
from django.db.models import Count
from django.utils.timezone import now
from datetime import date
def parent_dashboard(request):

    if 'parent_id' not in request.session:
        return redirect('parent_login')

    parent = Parent.objects.get(id=request.session['parent_id'])
    student = parent.student

    # Daily attendance (today)
    today = date.today()

    daily_attendance = AttendanceRecord.objects.filter(
        student=student,
        attendance__date=today
    )

    # Monthly attendance
    current_month = today.month
    current_year = today.year

    monthly_records = AttendanceRecord.objects.filter(
        student=student,
        attendance__date__month=current_month,
        attendance__date__year=current_year
    )

    present_count = monthly_records.filter(status='Present').count()
    absent_count = monthly_records.filter(status='Absent').count()
    late_count = monthly_records.filter(status='Late').count()

    # Internal marks
    internal_marks = InternalMark.objects.filter(student=student)

    # Total internal score
    total_scores = TotalInternalScore.objects.filter(
        student=student,
        published=True
    )

    # Fees
    fees = StudentFee.objects.filter(student=student)

    context = {
        'parent': parent,
        'student': student,
        'daily_attendance': daily_attendance,
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
        'internal_marks': internal_marks,
        'total_scores': total_scores,
        'fees': fees,
    }

    return render(request, "parent_dashboard.html", context)
def teacher_notifications(request):
    teacher_id = request.session.get('teacher_id')

    if not teacher_id:
        return redirect('teacher_login')

    notifications = Notification.objects.filter(
        user_type='Teacher',
        user_id=teacher_id
    ).order_by('-created_at')

    return render(request, 'teacher_notifications.html', {
        'notifications': notifications
    })
import json
import uuid
import os
from textwrap import wrap
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
def generate_tailored_content(job_title):
    """
    Creates professional, job-specific sentences and skills based on the job title.
    """
    job = job_title.title()
    job_lower = job_title.lower()
    
    # 1. Custom Soft Skills based on Job Category
    if any(keyword in job_lower for keyword in ["engineer", "developer", "technician", "electrician", "plumber"]):
        soft_skills = "Analytical Thinking, Technical Troubleshooting, Precision, Safety Consciousness, Detail Orientation."
    elif any(keyword in job_lower for keyword in ["manager", "lead", "hr", "director", "supervisor"]):
        soft_skills = "Strategic Leadership, Conflict Resolution, Team Building, Decision Making, Emotional Intelligence."
    elif any(keyword in job_lower for keyword in ["sales", "marketing", "support", "customer"]):
        soft_skills = "Persuasive Communication, Active Listening, Relationship Management, Negotiation, Customer Empathy."
    elif any(keyword in job_lower for keyword in ["designer", "artist", "writer", "creative"]):
        soft_skills = "Creative Problem Solving, Conceptual Thinking, Visual Communication, Receptivity to Feedback, Storytelling."
    else:
        # General Default
        soft_skills = "Adaptability, Professionalism, Time Management, Collaborative Teamwork, Effective Communication."

    # 2. Dynamic Templates for other sections
    return {
        "objective": f"Dedicated and detail-oriented {job} with a strong commitment to professional excellence. Seeking to leverage technical expertise and hands-on experience to contribute to high-quality service delivery and team success.",
        "hard_skills": f"{job} Operations, Safety Compliance, Technical Troubleshooting, Equipment Maintenance, Industry Standards.",
        "soft_skills": soft_skills,
        "activities": f"Member of professional {job} associations; Participant in industry-specific safety and skill workshops.",
        "awards": f"Outstanding Performance Recognition; Workplace Safety Excellence Award; {job} Certification.",
        "internship": f"Apprentice {job} - Gained extensive hands-on experience performing core {job} tasks, maintaining equipment, and ensuring customer satisfaction.",
        "project": f"{job} Efficiency Initiative: Assisted in a major service overhaul that improved operational workflow and reduced resource waste by 15%."
    }

def get_smart_value(data, key, job_title):
    """Checks if user provided data; if not, generates it dynamically."""
    user_val = data.get(key, "").strip()
    
    # Check if empty, 'none', or 'n/a'
    if not user_val or user_val.lower() in ["none", "n/a", ""]:
        tailored = generate_tailored_content(job_title)
        return tailored.get(key, "Information not provided")
    return user_val
def rchatbot(request):
    if request.method == "GET":
        return render(request, "rchatbot.html")

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    # 1. Capture the Job Title first
    job = data.get("job", "Professional").strip() or "Professional"
    name = data.get("name", "Applicant Name").strip() or "Applicant Name"
    
    # 2. Tailor every section to that Job
    objective = get_smart_value(data, 'objective', job)
    hard_skills = get_smart_value(data, 'hard_skills', job)
    soft_skills = get_smart_value(data, 'soft_skills', job)
    activities = get_smart_value(data, 'activities', job)
    awards = get_smart_value(data, 'awards', job)
    internship = get_smart_value(data, 'internship', job)
    project = get_smart_value(data, 'project', job)
    
    # 3. Basic info formatting
    edu_name = data.get('education', 'Diploma/Degree').strip() or 'Diploma/Degree'
    college = data.get('college', 'Technical Institute').strip() or 'Technical Institute'
    education = f"{edu_name} - {college}"
    cgpa = data.get('cgpa', 'N/A').strip() or 'N/A'
    languages = data.get('languages', 'English, Hindi').strip() or 'English, Hindi'

    content = f"""
OBJECTIVE
{objective}

EDUCATION
{education} | CGPA: {cgpa}

HARD SKILLS
{hard_skills}

SOFT SKILLS
{soft_skills}

CO-CURRICULAR ACTIVITIES
{activities}

ACHIEVEMENTS & AWARDS
{awards}

INTERNSHIP
{internship}

PROJECT
{project}

LANGUAGES
{languages}
"""

    # 4. PDF Generation
    filename = f"resume_{uuid.uuid4().hex}.pdf"
    resumes_dir = os.path.join(settings.MEDIA_ROOT, "resumes")
    os.makedirs(resumes_dir, exist_ok=True)
    path = os.path.join(resumes_dir, filename)
    create_pdf(path, data, content, name)

    return JsonResponse({
        "response": f"Resume for {job} generated successfully with tailored skills.",
        "pdf": settings.MEDIA_URL + "resumes/" + filename
    })

def create_pdf(path, data, content, name):
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    left_margin = 50
    y = height - 50

    c.setFont("Helvetica-Bold", 20)
    c.drawString(left_margin, y, name.upper())
    y -= 20
    c.setFont("Helvetica", 10)
    c.drawString(left_margin, y, f"Phone: {data.get('phone', 'N/A')} | Email: {data.get('email', 'N/A')}")
    y -= 30

    SECTION_TITLES = ["OBJECTIVE", "EDUCATION", "HARD SKILLS", "SOFT SKILLS", 
                      "CO-CURRICULAR ACTIVITIES", "ACHIEVEMENTS & AWARDS", 
                      "INTERNSHIP", "PROJECT", "LANGUAGES"]

    for line in content.split("\n"):
        line = line.strip()
        if not line:
            y -= 10
            continue
        if y < 60:
            c.showPage()
            y = height - 50

        if line.upper() in SECTION_TITLES:
            y -= 10
            c.setFont("Helvetica-Bold", 12)
            c.drawString(left_margin, y, line.upper())
            y -= 4
            c.line(left_margin, y, width - 50, y)
            y -= 15
            c.setFont("Helvetica", 10)
            continue

        wrapped = wrap(line, 90)
        for w in wrapped:
            c.drawString(left_margin, y, w)
            y -= 14
    c.save()