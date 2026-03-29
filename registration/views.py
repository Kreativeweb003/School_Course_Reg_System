from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from authentication.models import Student
from courses.models import Course
from .models import CourseRegistration, StudentCourse


@login_required
def remove_course(request, course_id):
    student = request.user.student

    StudentCourse.objects.filter(
        student=student,
        course_id=course_id
    ).delete()

    messages.success(request, "Course removed.")
    return redirect('my_courses')


@login_required
def add_course(request, course_id):
    student = request.user.student
    course = get_object_or_404(Course, id=course_id)

    # Prevent duplicates
    if StudentCourse.objects.filter(student=student, course=course).exists():
        messages.info(request, f"{course.name} already added.")
    else:
        StudentCourse.objects.create(student=student, course=course)
        messages.success(request, f"{course.name} added successfully.")

    return redirect('dashboard')




@login_required
def my_courses(request):
    student = request.user.student

    # Fetch all selected courses with related course data
    student_courses = StudentCourse.objects.filter(
        student=student
    ).select_related('course')

    # First Semester (semester = 1)
    first_semester_courses = student_courses.filter(
        course__semester=1
    )

    # Second Semester (semester = 2)
    second_semester_courses = student_courses.filter(
        course__semester=2
    )

    # Total Units Calculation
    first_semester_units = first_semester_courses.aggregate(
        total_units=Sum('course__unit')
    )['total_units'] or 0

    second_semester_units = second_semester_courses.aggregate(
        total_units=Sum('course__unit')
    )['total_units'] or 0

    return render(request, 'Dashboard/my_courses.html', {
        'first_semester_courses': first_semester_courses,
        'second_semester_courses': second_semester_courses,
        'first_semester_units': first_semester_units,
        'second_semester_units': second_semester_units,
    })


@login_required
def register(request):
    student = request.user.student

    # Get all courses in the student's cart
    student_courses = StudentCourse.objects.filter(student=student).select_related('course')

    if not student_courses.exists():
        messages.warning(request, "No courses in your selection to register.")
        return redirect('my_courses')

    # Delete old registered courses for this student
    CourseRegistration.objects.filter(student=student).delete()

    # Add new registrations
    new_registrations = [
        CourseRegistration(student=student, course=item.course, is_registered=True)
        for item in student_courses
    ]
    CourseRegistration.objects.bulk_create(new_registrations)

    # Clear the student's cart
    student_courses.delete()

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