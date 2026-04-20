import os
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.http import FileResponse
from accounts.models import SystemSettings, UserProfile
from django.contrib.auth.models import User
from datetime import datetime

# --- Onboarding specific views ---
def onboarding(request):
    """Unified Setup Screen: Enter Details OR Upload Database"""
    settings_obj = SystemSettings.get_settings()
    if settings_obj.is_setup_complete:
        return redirect('home')
        
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'new_setup':
            settings_obj.institution_name = request.POST.get('institution_name', 'My School')
            settings_obj.institution_address = request.POST.get('institution_address', '')
            settings_obj.official_email = request.POST.get('official_email', '')
            
            # Setup Admin Account
            admin_user = request.POST.get('admin_username', 'admin')
            admin_pass = request.POST.get('admin_password', 'admin')
            
            if not User.objects.filter(username=admin_user).exists():
                su = User.objects.create_superuser(username=admin_user, email=settings_obj.official_email, password=admin_pass)
                UserProfile.objects.create(user=su, role='admin')
            else:
                su = User.objects.get(username=admin_user)
                su.set_password(admin_pass)
                su.is_superuser = True
                su.is_staff = True
                su.save()
                UserProfile.objects.get_or_create(user=su, defaults={'role': 'admin'})
            
            settings_obj.is_setup_complete = True
            settings_obj.save()
            messages.success(request, "Setup complete! Please log in with your new Admin credentials.")
            return redirect('login_view')
            
        elif action == 'restore_backup':
            backup_file = request.FILES.get('backup_file')
            if backup_file:
                db_path = settings.DATABASES['default']['NAME']
                # Overwrite the db file
                with open(db_path, 'wb+') as destination:
                    for chunk in backup_file.chunks():
                        destination.write(chunk)
                messages.success(request, "Database restored successfully! Welcome back.")
                # We assume settings are loaded from the restored DB now!
                return redirect('home')
            else:
                messages.error(request, "Please provide a valid SQLite backup file.")
        
    return render(request, 'onboarding.html')

# --- Offline Backup Views ---

def download_backup(request):
    """Downloads the local db file"""
    db_path = settings.DATABASES['default']['NAME']
    if os.path.exists(db_path):
        date_str = datetime.now().strftime("%Y_%m_%d")
        settings_obj = SystemSettings.get_settings()
        safe_name = settings_obj.institution_name.replace(" ", "_")
        filename = f"{safe_name}_Backup_{date_str}.sqlite3"
        
        response = FileResponse(open(db_path, 'rb'), as_attachment=True, filename=filename)
        return response
    else:
        messages.error(request, "Database file not found.")
        return redirect('settings')

def upload_restore(request):
    """Triggers restoring the database locally"""
    if request.method == 'POST':
        backup_file = request.FILES.get('backup_file')
        if backup_file:
            db_path = settings.DATABASES['default']['NAME']
            # Overwrite the db file
            with open(db_path, 'wb+') as destination:
                for chunk in backup_file.chunks():
                    destination.write(chunk)
            messages.success(request, "Database restored successfully. Applications settings have been reverted.")
        else:
            messages.error(request, "Please attach a valid backup file.")
    return redirect('settings')

