from django.db import models
from django.contrib.auth.models import User


class CrewMember(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    default_slots = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=200)
    venue = models.CharField(max_length=200)
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_datetime']

    def __str__(self):
        return f"{self.title} - {self.venue}"


class EventRole(models.Model):
    event = models.ForeignKey(Event, related_name='event_roles', on_delete=models.CASCADE)
    role = models.ForeignKey(Role, related_name='event_roles', on_delete=models.CASCADE)
    slots = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('event', 'role')
        ordering = ['event', 'role']

    def __str__(self):
        return f"{self.event.title} - {self.role.name} ({self.slots} slots)"

    @property
    def assigned_count(self):
        return self.assignments.count()

    @property
    def available_slots(self):
        return self.slots - self.assigned_count


class Assignment(models.Model):
    event_role = models.ForeignKey(EventRole, related_name='assignments', on_delete=models.CASCADE)
    crew_member = models.ForeignKey(CrewMember, related_name='assignments', on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.CharField(max_length=100)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('event_role', 'crew_member')
        ordering = ['assigned_at']

    def __str__(self):
        return f"{self.crew_member.full_name} -> {self.event_role}"