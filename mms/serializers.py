from rest_framework import serializers
from .models import CrewMember, Role, Event, EventRole, Assignment


class CrewMemberSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = CrewMember
        fields = [
            'id', 'first_name', 'last_name', 'full_name', 'email', 
            'phone', 'notes', 'active', 'created_at', 'updated_at'
        ]


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = [
            'id', 'name', 'description', 'default_slots', 
            'created_at', 'updated_at'
        ]


class EventRoleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    assigned_count = serializers.ReadOnlyField()
    available_slots = serializers.ReadOnlyField()

    class Meta:
        model = EventRole
        fields = [
            'id', 'event', 'role', 'role_name', 'slots', 
            'assigned_count', 'available_slots', 'created_at', 'updated_at'
        ]


class EventSerializer(serializers.ModelSerializer):
    event_roles = EventRoleSerializer(many=True, read_only=True)

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'venue', 'start_datetime', 'end_datetime', 
            'notes', 'event_roles', 'created_at', 'updated_at'
        ]


class AssignmentSerializer(serializers.ModelSerializer):
    crew_member_name = serializers.CharField(source='crew_member.full_name', read_only=True)
    event_title = serializers.CharField(source='event_role.event.title', read_only=True)
    role_name = serializers.CharField(source='event_role.role.name', read_only=True)

    class Meta:
        model = Assignment
        fields = [
            'id', 'event_role', 'crew_member', 'crew_member_name',
            'event_title', 'role_name', 'assigned_at', 'assigned_by', 'notes'
        ]


class BulkAssignmentRequestSerializer(serializers.Serializer):
    assigned_by = serializers.CharField(max_length=100)
    assignments = serializers.ListField(
        child=serializers.DictField(
            child=serializers.IntegerField()
        )
    )

    def validate_assignments(self, value):
        for assignment in value:
            required_fields = ['event_id', 'role_id', 'crew_member_id']
            for field in required_fields:
                if field not in assignment:
                    raise serializers.ValidationError(f"Missing required field: {field}")
        return value


class BulkAssignmentResponseSerializer(serializers.Serializer):
    created = AssignmentSerializer(many=True)
    errors = serializers.ListField(child=serializers.DictField())