from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from .models import Club, Membership, Meeting, Attendance


def is_admin(user):
    return user.is_staff


@login_required
def dashboard(request):
    context = {
        'total_clubs': Club.objects.count(),
        'total_members': Membership.objects.values('student').distinct().count(),
        'total_meetings': Meeting.objects.count(),
        'clubs': Club.objects.annotate(member_count=Count('memberships')),
        'recent_meetings': Meeting.objects.select_related('club').order_by('-meeting_date')[:5],
    }
    if not request.user.is_staff:
        context['my_clubs'] = Club.objects.filter(memberships__student=request.user)
    return render(request, 'dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def meeting_list(request):
    meetings = Meeting.objects.select_related('club').annotate(marked=Count('attendance')).order_by('-meeting_date')
    return render(request, 'meeting_list.html', {'meetings': meetings})


@login_required
@user_passes_test(is_admin)
def mark_attendance(request, meeting_id):
    meeting = get_object_or_404(Meeting, id=meeting_id)
    members = User.objects.filter(membership__club=meeting.club).order_by('first_name', 'username')
    if request.method == 'POST':
        present_ids = request.POST.getlist('present')
        for m in members:
            Attendance.objects.update_or_create(meeting=meeting, student=m, defaults={'present': str(m.id) in present_ids})
        return redirect('meeting_list')
    marked = {a.student_id: a.present for a in meeting.attendance.all()}
    rows = [{'student': m, 'present': marked.get(m.id, True)} for m in members]
    return render(request, 'mark_attendance.html', {'meeting': meeting, 'rows': rows})