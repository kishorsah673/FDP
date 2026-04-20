from datetime import date
from django.db.models import Q
from .models import SystemSettings

def system_settings(request):
    """
    Globally inject SystemSettings and dynamic Notifications into all Django templates.
    """
    settings = SystemSettings.get_settings()
    
    # Generate dynamic notifications
    notifications = []
    
    # 1. Overdue Fees Notification
    try:
        from fees.models import StudentFee
        overdue_count = StudentFee.objects.filter(
            Q(status='pending') | Q(status='partially_paid'),
            fee_structure__due_date__lt=date.today()
        ).count()
        if overdue_count > 0:
            notifications.append({
                'id': 1,
                'title': 'Overdue Fees',
                'message': f'{overdue_count} students have overdue fees.',
                'icon': 'fas fa-money-bill-wave text-danger',
                'url': '/fees/?today=' + date.today().isoformat(),
                'time': 'Urgent'
            })
    except Exception:
        pass
        
    # 2. Setup Notice
    if not settings.is_setup_complete:
        notifications.append({
            'id': 2,
            'title': 'Setup Incomplete',
            'message': 'Please complete the school setup.',
            'icon': 'fas fa-exclamation-triangle text-warning',
            'url': '/onboarding/',
            'time': 'Action Required'
        })
        
    # 3. Simple static notice for general use
    notifications.append({
        'id': 3,
        'title': 'Welcome to School ERP',
        'message': 'System is running smoothly.',
        'icon': 'fas fa-check-circle text-success',
        'url': '/',
        'time': 'System'
    })
    
    # We can limit to top 5
    notifications = notifications[:5]

    return {
        'sys_settings': settings,
        'top_notifications': notifications,
        'unread_notif_count': len(notifications)
    }
