from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import StudentProfile, assign_group


def register_view(request):
    if request.user.is_authenticated:
        return redirect('activity_home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        age = request.POST.get('age', '').strip()
        gender = request.POST.get('gender', '').strip()
        course = request.POST.get('course', '').strip()

        if password != password2:
            messages.error(request, 'Las contraseñas no coinciden.')
            return render(request, 'accounts/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ese nombre de usuario ya existe.')
            return render(request, 'accounts/register.html')

        user = User.objects.create_user(username=username, email=email, password=password)
        group = assign_group()
        StudentProfile.objects.create(
            user=user,
            group=group,
            age=int(age) if age.isdigit() else None,
            gender=gender or None,
            course=course or None,
        )
        login(request, user)
        return redirect('pre_survey')

    return render(request, 'accounts/register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('activity_home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('activity_home')
        messages.error(request, 'Usuario o contraseña incorrectos.')

    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')
