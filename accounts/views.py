from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from accounts.models import UserProfile, SystemSettings

def portal_dispatcher(request):
    """Routes an authenticated user to their specific dashboard based on role."""
    if not request.user.is_authenticated:
        return redirect('login_view')
        
    try:
        profile = request.user.userprofile
        if profile.role == 'student':
            return redirect('student_dashboard')
        elif profile.role == 'teacher':
            return redirect('teacher_dashboard')
        else: # admin
            return redirect('admin_dashboard')
    except UserProfile.DoesNotExist:
        # Fallback if user has no profile (e.g. created via CLI)
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('login_view')

def multi_role_login_view(request):
    """Unified login page handling Admin, Teacher, and Student login dynamically."""
    # Ensure setup is complete before login is available
    settings_obj = SystemSettings.get_settings()
    if not settings_obj.is_setup_complete:
        return redirect('onboarding')

    if request.user.is_authenticated:
        return redirect('portal_dispatcher')

    if request.method == 'POST':
        action_role = request.POST.get('role', 'student')
        u = request.POST.get('username')
        p = request.POST.get('password')
        
        user = authenticate(request, username=u, password=p)
        
        if user is not None:
            # Check if role matches
            role_matches = False
            try:
                prof = user.userprofile
                if prof.role == action_role:
                    role_matches = True
            except UserProfile.DoesNotExist:
                # If they are superuser, let them login as admin anyway
                if user.is_superuser and action_role == 'admin':
                    role_matches = True
                    
            if role_matches:
                login(request, user)
                return redirect('portal_dispatcher')
            else:
                messages.error(request, f"Error: You do not have access to the {action_role.title()} portal.")
        else:
            messages.error(request, "Wrong ID or Password. Please try again.")
            
    return render(request, 'login.html', {
        'sys_settings': SystemSettings.get_settings()
    })

def logout_view(request):
    logout(request)
    messages.info(request, "You have been securely logged out.")
    return redirect('login_view')

from django.contrib.auth.decorators import login_required

@login_required
def student_dashboard(request):
    return render(request, 'student_dashboard.html')

@login_required
def teacher_dashboard(request):
    return render(request, 'teacher_dashboard.html')

from rest_framework import viewsets
from .models import UserProfile
from .serializers import UserProfileSerializer

class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer