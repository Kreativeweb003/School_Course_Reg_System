from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from authentication.models import Student
from courses.models import Course
from registration.models import CourseRegistration


@login_required
def dashboard(request):
    student = request.user.student
    courses = Course.objects.filter(
        department=student.department,
        level=student.level
    ).order_by('semester', 'code')

    # IDs of courses already in the cart or registered
    registered_course_ids = CourseRegistration.objects.filter(
        student=student
    ).values_list('course_id', flat=True)

    return render(request, 'Dashboard/dashboard.html', {
        'student': student,
        'courses': courses,
        'registered_course_ids': registered_course_ids
    })











