from django.urls import path
from . import views

urlpatterns = [
    path('download/', views.download_backup, name='drive_backup_manual'),
    path('upload/', views.upload_restore, name='drive_restore'),
]
