from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum

from authentication.models import Student
from courses.models import Course
from registration.models import CourseRegistration





@login_required
def add_course(request, course_id):
    student = request.user.student
    course = get_object_or_404(Course, id=course_id)

    existing = CourseRegistration.objects.filter(student=student, course=course).first()

    if existing and existing.is_registered:
        messages.warning(request, "Course already registered.")
        return redirect('dashboard')

    if existing and not existing.is_registered:
        messages.info(request, "Course already in your selection.")
        return redirect('dashboard')

    CourseRegistration.objects.create(student=student, course=course, is_registered=False)
    messages.success(request, f"{course.name} added to your selection.")
    return redirect('dashboard')


@login_required
def remove_course(request, course_id):
    student = request.user.student
    deleted, _ = CourseRegistration.objects.filter(
        student=student,
        course_id=course_id,
        is_registered=False
    ).delete()

    if deleted:
        messages.success(request, "Course removed from selection.")
    else:
        messages.warning(request, "Cannot remove registered course.")

    return redirect('my_courses')


@login_required
def my_courses(request):
    student = request.user.student
    courses = CourseRegistration.objects.filter(
        student=student,
        is_registered=False
    ).select_related('course')

    first_semester_courses = courses.filter(course__semester=1)
    second_semester_courses = courses.filter(course__semester=2)

    first_semester_units = first_semester_courses.aggregate(total=Sum('course__unit'))['total'] or 0
    second_semester_units = second_semester_courses.aggregate(total=Sum('course__unit'))['total'] or 0

    return render(request, 'Dashboard/my_courses.html', {
        'first_semester_courses': first_semester_courses,
        'second_semester_courses': second_semester_courses,
        'first_semester_units': first_semester_units,
        'second_semester_units': second_semester_units,
    })


@login_required
def register(request):
    student = request.user.student

    # Fetch all courses in the cart (is_registered=False)
    selected_courses = CourseRegistration.objects.filter(student=student, is_registered=False)

    if not selected_courses.exists():
        messages.error(request, "No courses selected to register.")
        return redirect('my_courses')

    # ✅ Delete old registered courses if any
    CourseRegistration.objects.filter(student=student, is_registered=True).delete()

    # ✅ Register new courses (set is_registered=True)
    selected_courses.update(is_registered=True)

    messages.success(request, "Courses registered successfully!")
    return redirect('registered_courses')


@login_required
def registered_courses(request):
    student = request.user.student
    courses = CourseRegistration.objects.filter(student=student, is_registered=True).select_related('course')

    first_semester_courses = courses.filter(course__semester=1)
    second_semester_courses = courses.filter(course__semester=2)

    first_semester_units = first_semester_courses.aggregate(total=Sum('course__unit'))['total'] or 0
    second_semester_units = second_semester_courses.aggregate(total=Sum('course__unit'))['total'] or 0

    return render(request, 'Dashboard/registered_courses.html', {
        'first_semester_courses': first_semester_courses,
        'second_semester_courses': second_semester_courses,
        'first_semester_units': first_semester_units,
        'second_semester_units': second_semester_units,
    })