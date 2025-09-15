from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import CrewMember, Role, Event, EventRole, Assignment
from datetime import datetime, timezone


class BulkAssignTestCase(APITestCase):
    def setUp(self):
        # Create a test user and get JWT token
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Create test data
        self.crew_member = CrewMember.objects.create(
            first_name='John',
            last_name='Doe',
            email='john.doe@example.com',
            active=True
        )
        
        self.role = Role.objects.create(
            name='Sound Engineer',
            description='Handles audio equipment',
            default_slots=2
        )
        
        self.event = Event.objects.create(
            title='Concert Night',
            venue='Main Hall',
            start_datetime=datetime(2024, 1, 15, 19, 0, tzinfo=timezone.utc),
            end_datetime=datetime(2024, 1, 15, 23, 0, tzinfo=timezone.utc)
        )

    def test_bulk_assign_success(self):
        """Test successful bulk assignment"""
        url = reverse('assignment-bulk-assign')
        data = {
            'assigned_by': 'Test Manager',
            'assignments': [
                {
                    'event_id': self.event.id,
                    'role_id': self.role.id,
                    'crew_member_id': self.crew_member.id
                }
            ]
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['created']), 1)
        self.assertEqual(len(response.data['errors']), 0)
        
        # Verify EventRole was created
        event_role = EventRole.objects.get(event=self.event, role=self.role)
        self.assertEqual(event_role.slots, self.role.default_slots)
        
        # Verify Assignment was created
        assignment = Assignment.objects.get(
            event_role=event_role,
            crew_member=self.crew_member
        )
        self.assertEqual(assignment.assigned_by, 'Test Manager')

    def test_bulk_assign_slots_full_error(self):
        """Test error when no available slots"""
        # Create EventRole with 1 slot
        event_role = EventRole.objects.create(
            event=self.event,
            role=self.role,
            slots=1
        )
        
        # Create another crew member to fill the slot
        other_crew = CrewMember.objects.create(
            first_name='Jane',
            last_name='Smith',
            email='jane.smith@example.com',
            active=True
        )
        
        # Fill the slot
        Assignment.objects.create(
            event_role=event_role,
            crew_member=other_crew,
            assigned_by='Previous Manager'
        )
        
        url = reverse('assignment-bulk-assign')
        data = {
            'assigned_by': 'Test Manager',
            'assignments': [
                {
                    'event_id': self.event.id,
                    'role_id': self.role.id,
                    'crew_member_id': self.crew_member.id
                }
            ]
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['created']), 0)
        self.assertEqual(len(response.data['errors']), 1)
        self.assertIn('No available slots', response.data['errors'][0]['error'])

    def test_bulk_assign_duplicate_error(self):
        """Test error when assignment already exists"""
        # Create EventRole and Assignment
        event_role = EventRole.objects.create(
            event=self.event,
            role=self.role,
            slots=2
        )
        Assignment.objects.create(
            event_role=event_role,
            crew_member=self.crew_member,
            assigned_by='Previous Manager'
        )
        
        url = reverse('assignment-bulk-assign')
        data = {
            'assigned_by': 'Test Manager',
            'assignments': [
                {
                    'event_id': self.event.id,
                    'role_id': self.role.id,
                    'crew_member_id': self.crew_member.id
                }
            ]
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['created']), 0)
        self.assertEqual(len(response.data['errors']), 1)
        self.assertIn('Assignment already exists', response.data['errors'][0]['error'])

    def test_bulk_assign_invalid_reference(self):
        """Test error with invalid IDs"""
        url = reverse('assignment-bulk-assign')
        data = {
            'assigned_by': 'Test Manager',
            'assignments': [
                {
                    'event_id': 9999,  # Non-existent event
                    'role_id': self.role.id,
                    'crew_member_id': self.crew_member.id
                }
            ]
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['created']), 0)
        self.assertEqual(len(response.data['errors']), 1)
        self.assertIn('Invalid reference', response.data['errors'][0]['error'])