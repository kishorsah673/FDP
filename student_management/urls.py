from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from accounts.views import UserProfileViewSet
from students.views import StudentViewSet
from teachers.views import TeacherViewSet
from classes.views import ClassViewSet
from attendance.views import AttendanceViewSet
from exams.views import MarksViewSet
from . import views
from drive_backup import views as db_views
from accounts import views as account_views
from django.contrib.auth.decorators import user_passes_test

def is_admin(user):
    return user.is_authenticated

admin_required = user_passes_test(is_admin, login_url='login_view')

router = DefaultRouter()
router.register(r'profiles', UserProfileViewSet)
router.register(r'students', StudentViewSet)
router.register(r'teachers', TeacherViewSet)
router.register(r'classes', ClassViewSet)
router.register(r'attendance', AttendanceViewSet)
router.register(r'marks', MarksViewSet)

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('api/', include(router.urls)),
    
    # Portals & Authentication
    path('login/', account_views.multi_role_login_view, name='login_view'),
    path('logout/', account_views.logout_view, name='logout'),
    path('', account_views.portal_dispatcher, name='portal_dispatcher'),
    
    # Dashboards
    path('admin-dashboard/', admin_required(views.home), name='admin_dashboard'),
    path('student-dashboard/', account_views.student_dashboard, name='student_dashboard'),
    path('teacher-dashboard/', account_views.teacher_dashboard, name='teacher_dashboard'),
    
    path('settings/', admin_required(views.settings_page), name='settings'),
    # Students
    path('students/', admin_required(views.StudentListView.as_view()), name='students'),
    path('students/add/', admin_required(views.StudentCreateView.as_view()), name='student_add'),
    path('students/<int:pk>/', admin_required(views.StudentDetailView.as_view()), name='student_detail'),
    path('students/<int:pk>/edit/', admin_required(views.StudentUpdateView.as_view()), name='student_edit'),
    path('students/<int:pk>/delete/', admin_required(views.StudentDeleteView.as_view()), name='student_delete'),
    # Teachers
    path('teachers/', admin_required(views.TeacherListView.as_view()), name='teachers'),
    path('teachers/add/', admin_required(views.TeacherCreateView.as_view()), name='teacher_add'),
    path('teachers/<int:pk>/edit/', admin_required(views.TeacherUpdateView.as_view()), name='teacher_edit'),
    path('teachers/<int:pk>/delete/', admin_required(views.TeacherDeleteView.as_view()), name='teacher_delete'),
    # Classes
    path('classes/', admin_required(views.ClassListView.as_view()), name='classes'),
    path('classes/add/', admin_required(views.ClassCreateView.as_view()), name='class_add'),
    path('classes/<int:pk>/edit/', admin_required(views.ClassUpdateView.as_view()), name='class_edit'),
    path('classes/<int:pk>/delete/', admin_required(views.ClassDeleteView.as_view()), name='class_delete'),
    # Attendance
    path('attendance/', admin_required(views.AttendanceListView.as_view()), name='attendance'),
    path('attendance/add/', admin_required(views.AttendanceCreateView.as_view()), name='attendance_add'),
    path('attendance/bulk/', admin_required(views.bulk_attendance), name='bulk_attendance'),
    path('attendance/<int:pk>/edit/', admin_required(views.AttendanceUpdateView.as_view()), name='attendance_edit'),
    path('attendance/<int:pk>/delete/', admin_required(views.AttendanceDeleteView.as_view()), name='attendance_delete'),
    # Marks
    path('marks/', admin_required(views.MarksListView.as_view()), name='marks'),
    path('marks/add/', admin_required(views.MarksCreateView.as_view()), name='marks_add'),
    path('marks/<int:pk>/edit/', admin_required(views.MarksUpdateView.as_view()), name='marks_edit'),
    path('marks/<int:pk>/delete/', admin_required(views.MarksDeleteView.as_view()), name='marks_delete'),
    # Subjects
    # Note: If these include files have their own routes, wait.. we should wrap them at their own level or here. 
    # Wrapper on include() is not directly supported in django like this. Let's leave include() as is and protect them within their URLs if needed.
    path('subjects/', include('subjects.urls')),
    # Timetable
    path('timetable/', include('timetable.urls')),
    # Fees
    path('fees/', include('fees.urls')),
    # Progress (student weekly/monthly task tracker)
    path('progress/', include('progress.urls')),
    path('backup/', include('drive_backup.urls')),
    path('onboarding/', db_views.onboarding, name='onboarding'),
]
