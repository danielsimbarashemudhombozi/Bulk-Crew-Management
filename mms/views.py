from django.db import transaction
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import CrewMember, Role, Event, EventRole, Assignment
from .serializers import (
    CrewMemberSerializer, RoleSerializer, EventSerializer, 
    EventRoleSerializer, AssignmentSerializer,
    BulkAssignmentRequestSerializer, BulkAssignmentResponseSerializer
)


class CrewMemberViewSet(viewsets.ModelViewSet):
    queryset = CrewMember.objects.all()
    serializer_class = CrewMemberSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['active']
    search_fields = ['first_name', 'last_name', 'email']
    ordering_fields = ['first_name', 'last_name', 'email', 'created_at']


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'default_slots', 'created_at']


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['title', 'venue']
    ordering_fields = ['title', 'start_datetime', 'end_datetime', 'created_at']


class EventRoleViewSet(viewsets.ModelViewSet):
    queryset = EventRole.objects.all()
    serializer_class = EventRoleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['event', 'role']
    ordering_fields = ['event', 'role', 'slots', 'created_at']


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['event_role', 'crew_member', 'assigned_by']
    search_fields = ['crew_member__first_name', 'crew_member__last_name', 'assigned_by']
    ordering_fields = ['assigned_at', 'assigned_by']

    @swagger_auto_schema(
        method='post',
        request_body=BulkAssignmentRequestSerializer,
        responses={
            200: BulkAssignmentResponseSerializer,
            400: 'Bad Request'
        },
        operation_description="Bulk assign crew members to event roles"
    )
    @action(detail=False, methods=['post'], url_path='bulk-assign')
    def bulk_assign(self, request):
        """
        Bulk assign crew members to event roles.
        
        Accepts a JSON payload with assigned_by and a list of assignments.
        Each assignment should have event_id, role_id, and crew_member_id.
        
        Returns created assignments and any errors encountered.
        """
        serializer = BulkAssignmentRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        assigned_by = serializer.validated_data['assigned_by']
        assignments_data = serializer.validated_data['assignments']
        
        created_assignments = []
        errors = []

        with transaction.atomic():
            for i, assignment_data in enumerate(assignments_data):
                try:
                    event_id = assignment_data['event_id']
                    role_id = assignment_data['role_id']
                    crew_member_id = assignment_data['crew_member_id']

                    # Get or create EventRole
                    try:
                        event = Event.objects.get(id=event_id)
                        role = Role.objects.get(id=role_id)
                        crew_member = CrewMember.objects.get(id=crew_member_id)
                    except (Event.DoesNotExist, Role.DoesNotExist, CrewMember.DoesNotExist) as e:
                        errors.append({
                            'index': i,
                            'assignment': assignment_data,
                            'error': f'Invalid reference: {str(e)}'
                        })
                        continue

                    # Get or create EventRole
                    event_role, created = EventRole.objects.get_or_create(
                        event=event,
                        role=role,
                        defaults={'slots': role.default_slots}
                    )

                    # Check if assignment already exists
                    existing_assignment = Assignment.objects.filter(
                        event_role=event_role,
                        crew_member=crew_member
                    ).first()

                    if existing_assignment:
                        errors.append({
                            'index': i,
                            'assignment': assignment_data,
                            'error': 'Assignment already exists'
                        })
                        continue

                    # Check available slots
                    if event_role.available_slots <= 0:
                        errors.append({
                            'index': i,
                            'assignment': assignment_data,
                            'error': f'No available slots for role {role.name} in event {event.title}'
                        })
                        continue

                    # Create assignment
                    assignment = Assignment.objects.create(
                        event_role=event_role,
                        crew_member=crew_member,
                        assigned_by=assigned_by
                    )
                    created_assignments.append(assignment)

                except Exception as e:
                    errors.append({
                        'index': i,
                        'assignment': assignment_data,
                        'error': f'Unexpected error: {str(e)}'
                    })

        # Serialize the results
        created_serializer = AssignmentSerializer(created_assignments, many=True)
        
        response_data = {
            'created': created_serializer.data,
            'errors': errors
        }

        return Response(response_data, status=status.HTTP_200_OK)