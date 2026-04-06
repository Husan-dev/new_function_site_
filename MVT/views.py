from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from .forms import (RegisterForm, LoginForm, ChangePasswordForm,
                    ProfileForm, ResetEmailForm, ResetCodeForm, SetNewPasswordForm)
from .models import UserProfile, PasswordResetCode
from datetime import timedelta


def register(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user  = form.save()
            token = default_token_generator.make_token(user)
            uid   = urlsafe_base64_encode(force_bytes(user.pk))
            link  = request.build_absolute_uri(f'/verify-email/{uid}/{token}/')
            send_mail(
                'Emailingizni tasdiqlang',
                f'Salom {user.username}!\n\nHavolani bosing:\n{link}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
            )
            messages.success(request, "Ro'yxatdan o'tdingiz! Emailingizni tasdiqlang.")
            return redirect('login')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def verify_email(request, uidb64, token):
    try:
        uid  = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except Exception:
        user = None
    if user and default_token_generator.check_token(user, token):
        prof, _ = UserProfile.objects.get_or_create(user=user)
        prof.is_verified = True
        prof.save()
        messages.success(request, "Email tasdiqlandi! Endi kirishingiz mumkin.")
    else:
        messages.error(request, "Havola yaroqsiz yoki muddati tugagan.")
    return redirect('login')


def loginn(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, f"Xush kelibsiz, {request.user.username}!")
            return redirect('index')
        messages.error(request, "Foydalanuvchi nomi yoki parol noto'g'ri.")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Tizimdan chiqdingiz.")
    return redirect('login')


@login_required
def profile(request):
    prof, _ = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {'profile': prof})


@login_required
def edit_profile(request):
    prof, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=prof)
        if form.is_valid():
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name  = form.cleaned_data.get('last_name', '')
            request.user.email      = form.cleaned_data.get('email', '')
            request.user.save()
            form.save()
            messages.success(request, "Profil yangilandi!")
            return redirect('profile')
    else:
        form = ProfileForm(instance=prof, initial={
            'first_name': request.user.first_name,
            'last_name':  request.user.last_name,
            'email':      request.user.email,
        })
    return render(request, 'accounts/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            update_session_auth_hash(request, form.save())
            messages.success(request, "Parol o'zgartirildi!")
            return redirect('profile')
    else:
        form = ChangePasswordForm(request.user)
    return render(request, 'accounts/change_password.html', {'form': form})


def reset_password(request):
    if request.method == 'POST':
        form = ResetEmailForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.filter(email=email).first()
            PasswordResetCode.objects.filter(user=user).delete()
            obj   = PasswordResetCode.objects.create(user=user)
            send_mail(
                'Parolni tiklash kodi',
                f'Salom {user.username}!\n\nKodingiz: {obj.code}\n\nKod 10 daqiqa amal qiladi.',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
            )
            request.session['reset_email'] = email
            messages.success(request, f"{email} ga 6 xonali kod yuborildi.")
            return redirect('veryfiy_code')
    else:
        form = ResetEmailForm()
    return render(request, 'accounts/reset_step1.html', {'form': form})


def veryfiy_code(request):
    email = request.session.get('reset_email')
    if not email:
        return redirect('reset_password')
    if request.method == 'POST':
        form = ResetCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']
            try:
                user = User.objects.filter(email=email).first()
                code_obj = PasswordResetCode.objects.filter(
                    user=user, code=code, is_published=False
                ).latest('created_at')
                if timezone.now() - code_obj.created_at > timedelta(minutes=10):
                    messages.error(request, "Kod muddati tugagan. Qaytadan yuboring.")
                    return redirect('reset_password')
                request.session['reset_user_id'] = user.id
                return redirect('new_password')
            except PasswordResetCode.DoesNotExist:
                messages.error(request, "Kod noto'g'ri. Qayta urinib ko'ring.")
    else:
        form = ResetCodeForm()
    return render(request, 'accounts/reset_step2.html', {'form': form, 'email': email})


def new_password(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('reset_password')
    if request.method == 'POST':
        form = SetNewPasswordForm(request.POST)
        if form.is_valid():
            user = User.objects.get(id=user_id)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            PasswordResetCode.objects.filter(user=user, is_published=False).update(is_published=True)
            del request.session['reset_email']
            del request.session['reset_user_id']
            messages.success(request, "Parol muvaffaqiyatli yangilandi!")
            return redirect('login')
    else:
        form = SetNewPasswordForm()
    return render(request, 'accounts/reset_step3.html', {'form': form})
