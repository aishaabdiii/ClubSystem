from django.contrib import admin
from .models import Club, Membership, Meeting, Attendance

admin.site.register(Club)
admin.site.register(Membership)
admin.site.register(Meeting)
admin.site.register(Attendance)