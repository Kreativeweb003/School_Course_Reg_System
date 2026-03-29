import uuid
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import User
from .models import Department, Student
from .models import Level


def student_register(request):
    if request.method == "POST":
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        department_id = request.POST.get('department')
        level_id = request.POST.get('level')

        # Normalize email
        if email:
            email = email.lower().strip()

        # Validate email uniqueness
        if email and User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('register')

        # Generate username automatically from first+last name
        base_username = (first_name + last_name).lower()
        username = base_username
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{uuid.uuid4().hex[:4]}"

        # Create user
        user = User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password
        )

        # Assign department
        try:
            department = Department.objects.get(id=department_id)
        except Department.DoesNotExist:
            messages.error(request, "Invalid department selected")
            user.delete()
            return redirect('register')

        # Assign level
        try:
            level = Level.objects.get(id=level_id)
        except Level.DoesNotExist:
            messages.error(request, "Invalid level selected")
            user.delete()
            return redirect('register')

        # Create student (matric number auto-generated in save)
        student = Student.objects.create(
            user=user,
            department=department,
            level=level
        )

        messages.success(
            request,
            f"Account created! Your matric number is {student.matric_number}"
        )
        return redirect('login')

    # GET request
    departments = Department.objects.all()
    levels = Level.objects.all()
    return render(request, 'authentication/register.html', {'departments': departments, 'levels': levels})




def login(request):
    if request.method == "POST":
        identifier = request.POST.get('identifier')
        password = request.POST.get('password')

        user = None

        # Try login by email, matric number, or username
        try:
            user = User.objects.get(email__iexact=identifier)
        except User.DoesNotExist:
            try:
                student = Student.objects.get(matric_number__iexact=identifier)
                user = student.user
            except Student.DoesNotExist:
                try:
                    user = User.objects.get(username__iexact=identifier)
                except User.DoesNotExist:
                    user = None

        if user:
            user = authenticate(request, username=user.username, password=password)
            if user:
                auth_login(request, user)
                return redirect('dashboard')

        messages.error(request, "Invalid login credentials")
        return redirect('login')

    return render(request, 'authentication/login.html')



def logout_view(request):
    auth_logout(request)
    return redirect('login')
