from django.contrib import admin
from .models import CrewMember, Role, Event, EventRole, Assignment


@admin.register(CrewMember)
class CrewMemberAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'phone', 'active', 'created_at']
    list_filter = ['active', 'created_at']
    search_fields = ['first_name', 'last_name', 'email']
    ordering = ['last_name', 'first_name']


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'default_slots', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'venue', 'start_datetime', 'end_datetime']
    list_filter = ['start_datetime', 'venue']
    search_fields = ['title', 'venue']
    date_hierarchy = 'start_datetime'
    ordering = ['start_datetime']


class AssignmentInline(admin.TabularInline):
    model = Assignment
    extra = 0
    readonly_fields = ['assigned_at']


@admin.register(EventRole)
class EventRoleAdmin(admin.ModelAdmin):
    list_display = ['event', 'role', 'slots', 'assigned_count', 'available_slots']
    list_filter = ['event', 'role']
    search_fields = ['event__title', 'role__name']
    inlines = [AssignmentInline]
    
    def assigned_count(self, obj):
        return obj.assigned_count
    assigned_count.short_description = 'Assigned'
    
    def available_slots(self, obj):
        return obj.available_slots
    available_slots.short_description = 'Available'


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['crew_member', 'event_role', 'assigned_by', 'assigned_at']
    list_filter = ['assigned_at', 'assigned_by', 'event_role__event']
    search_fields = [
        'crew_member__first_name', 'crew_member__last_name',
        'event_role__event__title', 'event_role__role__name',
        'assigned_by'
    ]
    readonly_fields = ['assigned_at']
    ordering = ['-assigned_at']