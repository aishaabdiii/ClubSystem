from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from clubs import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('meetings/', views.meeting_list, name='meeting_list'),
    path('meetings/<int:meeting_id>/attendance/', views.mark_attendance, name='mark_attendance'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('clubs/', views.club_list, name='club_list'),
    path('clubs/join/<int:club_id>/', views.join_club, name='join_club'),
    path('clubs/leave/<int:club_id>/', views.leave_club, name='leave_club'),
    path('reports/attendance/', views.attendance_report, name='attendance_report'),
    path('my-meetings/', views.my_meetings, name='my_meetings'),
    path('my-meetings/<int:meeting_id>/checkin/', views.check_in, name='check_in'),
    path('reports/students/', views.student_summary, name='student_summary'),
    path('reports/members/', views.membership_list, name='membership_list'),
]