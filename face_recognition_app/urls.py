from django.urls import path
from . import views

urlpatterns = [
    # Hub & Attendance
    path('', views.index, name='index'), # New Hub
    path('identify/', views.identify_student, name='mark_attendance'), # Step 1: Roll No (Renamed from old index)
    path('attendance/', views.mark_attendance, name='attendance'), # Step 2: Selfie (Existing)
    
    # Secure Student Portal
    path('student/login/', views.student_login_secure, name='student_login'), # Secure Login
    path('student/register/', views.student_register, name='student_register'), # Registration
    path('student/status/<path:student_id>/', views.registration_status, name='registration_status'), # Status Check
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/logout/', views.student_logout, name='student_logout'),

    # Admin Management
    # Use <path:student_id> to allow slashes in Roll Numbers (e.g. FA21/BCS/001)
    path('dashboard/', views.student_list, name='student_list'),
    path('add/', views.add_student, name='add_student'),
    path('edit/<path:student_id>/', views.edit_student, name='edit_student'),
    path('view-student/<path:student_id>/', views.admin_student_detail, name='admin_student_detail'),
    path('delete/<path:student_id>/', views.delete_student, name='delete_student'),
    path('approvals/', views.admin_approvals, name='admin_approvals'),
    
    # Advanced Features
    path('export_csv/', views.export_attendance_csv, name='export_attendance_csv'),
    path('bulk_attendance/', views.bulk_attendance, name='bulk_attendance'),
    path('bulk_attendance/', views.bulk_attendance, name='bulk_attendance'),
    path('update_status/', views.update_attendance_status, name='update_attendance_status'),
    path('attendance/toggle-date/<path:student_id>/<str:date_str>/', views.toggle_attendance_date, name='toggle_attendance_date'),
]