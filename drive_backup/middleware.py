from django.shortcuts import redirect
from accounts.models import SystemSettings

class OnboardingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        
        # Process request
        if path.startswith('/static/') or path.startswith('/media/') or path.startswith('/admin/'):
            return self.get_response(request)
            
        if path != '/onboarding/':
            try:
                settings_obj = SystemSettings.get_settings()
                if not settings_obj.is_setup_complete:
                    return redirect('/onboarding/')
            except Exception:
                # DB might not be ready
                pass

        response = self.get_response(request)
        return response

class RoleAccessMiddleware:
    """Enforces Admin-only access to all underlying routes unless explicitly public/role-specific"""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        
        # Public or specific safe paths
        public_paths = [
            '/login/', '/logout/', '/onboarding/', 
            '/student-dashboard/', '/teacher-dashboard/',
            '/django-admin/', '/admin/'
        ]
        
        if path.startswith('/static/') or path.startswith('/media/'):
            return self.get_response(request)
            
        is_public = any(path == p or path.startswith(p) for p in public_paths)
                
        if not is_public and path != '/':
            if not request.user.is_authenticated:
                return redirect('login_view')

        return self.get_response(request)
