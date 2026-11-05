from django.db import models
from django.contrib.auth.models import User


class Club(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    patron = models.CharField(max_length=100)
    meeting_day = models.CharField(max_length=20)

    def __str__(self):
        return self.name


class Membership(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='memberships')
    date_joined = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.club.name}"


class Meeting(models.Model):
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='meetings')
    meeting_date = models.DateField()
    venue = models.CharField(max_length=100)
    agenda = models.TextField(blank=True)

    def __str__(self):
        return f"{self.club.name} - {self.meeting_date}"


class Attendance(models.Model):
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='attendance')
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    present = models.BooleanField(default=True)

    class Meta:
        unique_together = ('meeting', 'student')

    def __str__(self):
        return f"{self.student.username} - {self.meeting}"