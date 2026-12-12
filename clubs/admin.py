from django.contrib import admin
from .models import Club, Membership, Meeting, Attendance

admin.site.register(Club)
admin.site.register(Membership)
admin.site.register(Meeting)
admin.site.register(Attendance)

from django.contrib.auth.models import Group
from django.contrib.auth.admin import GroupAdmin

admin.site.unregister(Group)


@admin.register(Group)
class MyGroupAdmin(GroupAdmin):
    list_display = ('name', 'members')
    readonly_fields = ('members',)

    def members(self, obj):
        names = [u.get_full_name() or u.username for u in obj.user_set.all()]
        return ', '.join(names) or 'No members yet'