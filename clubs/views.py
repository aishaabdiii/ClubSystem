from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from .models import Club, Membership, Meeting, Attendance


def is_admin(user):
    return user.is_staff


def is_student(user):
    return not user.is_staff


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


@login_required
def club_list(request):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', 'all')
    clubs = Club.objects.annotate(member_count=Count('memberships')).order_by('name')
    joined = set(Membership.objects.filter(student=request.user).values_list('club_id', flat=True))
    if q:
        clubs = clubs.filter(name__icontains=q)
    if status == 'joined':
        clubs = clubs.filter(id__in=joined)
    elif status == 'not_joined':
        clubs = clubs.exclude(id__in=joined)
    return render(request, 'club_list.html', {'clubs': clubs, 'joined': joined, 'q': q, 'status': status})

@login_required
@user_passes_test(is_student)
def join_club(request, club_id):
    if request.method == 'POST':
        club = get_object_or_404(Club, id=club_id)
        Membership.objects.get_or_create(student=request.user, club=club)
        messages.success(request, 'You joined ' + club.name + '.')
    return redirect('club_list')


@login_required
@user_passes_test(is_student)
def leave_club(request, club_id):
    if request.method == 'POST':
        club = get_object_or_404(Club, id=club_id)
        Membership.objects.filter(student=request.user, club=club).delete()
        messages.success(request, 'You left ' + club.name + '.')
    return redirect('club_list')


@login_required
def attendance_report(request):
    if not request.user.is_staff:
        return redirect('dashboard')
    club_id = request.GET.get('club', '')
    meetings = Meeting.objects.select_related('club').order_by('-meeting_date')
    if club_id:
        meetings = meetings.filter(club_id=club_id)
    rows = []
    for meeting in meetings:
        total = Membership.objects.filter(club=meeting.club).count()
        present = meeting.attendance.filter(present=True).count()
        percent = round(present * 100 / total) if total else 0
        rows.append({'meeting': meeting, 'total': total, 'present': present, 'percent': percent})
    return render(request, 'attendance_report.html', {'rows': rows, 'clubs': Club.objects.order_by('name'), 'club_id': club_id})
@login_required
@user_passes_test(is_student)
def my_meetings(request):
    from datetime import date
    club_ids = Membership.objects.filter(student=request.user).values_list('club_id', flat=True)
    meetings = Meeting.objects.filter(club_id__in=club_ids).select_related('club').order_by('-meeting_date')
    marked = set(Attendance.objects.filter(student=request.user, present=True).values_list('meeting_id', flat=True))
    rows = []
    for m in meetings:
        rows.append({'meeting': m, 'present': m.id in marked, 'open': m.meeting_date <= date.today()})
    return render(request, 'my_meetings.html', {'rows': rows})


@login_required
@user_passes_test(is_student)
def check_in(request, meeting_id):
    from datetime import date
    if request.method == 'POST':
        meeting = get_object_or_404(Meeting, id=meeting_id)
        is_member = Membership.objects.filter(student=request.user, club=meeting.club).exists()
        if is_member and meeting.meeting_date <= date.today():
            Attendance.objects.update_or_create(meeting=meeting, student=request.user, defaults={'present': True})
            messages.success(request, 'You are marked present for ' + meeting.club.name + '.')
    return redirect('my_meetings')

@login_required
def student_summary(request):
    if not request.user.is_staff:
        return redirect('dashboard')
    from datetime import date
    from django.db.models import Q
    q = request.GET.get('q', '').strip()
    students = User.objects.filter(is_staff=False).order_by('first_name', 'username')
    if q:
        students = students.filter(Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q))
    rows = []
    for s in students:
        club_ids = Membership.objects.filter(student=s).values_list('club_id', flat=True)
        held = Meeting.objects.filter(club_id__in=club_ids, meeting_date__lte=date.today()).count()
        attended = Attendance.objects.filter(student=s, present=True, meeting__club_id__in=club_ids, meeting__meeting_date__lte=date.today()).count()
        percent = round(attended * 100 / held) if held else 0
        rows.append({'name': s.get_full_name() or s.username, 'username': s.username, 'held': held, 'attended': attended, 'percent': percent})
    return render(request, 'student_summary.html', {'rows': rows, 'q': q})

@login_required
def membership_list(request):
    if not request.user.is_staff:
        return redirect('dashboard')
    club_id = request.GET.get('club', '')
    memberships = Membership.objects.select_related('student', 'club').order_by('club__name', 'student__first_name', 'student__username')
    if club_id:
        memberships = memberships.filter(club_id=club_id)
    rows = []
    for m in memberships:
        rows.append({'club': m.club.name, 'name': m.student.get_full_name() or m.student.username, 'username': m.student.username, 'joined': m.date_joined})
    return render(request, 'membership_list.html', {'rows': rows, 'clubs': Club.objects.order_by('name'), 'club_id': club_id})