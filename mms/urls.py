from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'crew', views.CrewMemberViewSet)
router.register(r'roles', views.RoleViewSet)
router.register(r'events', views.EventViewSet)
router.register(r'event-roles', views.EventRoleViewSet)
router.register(r'assignments', views.AssignmentViewSet)

urlpatterns = [
    path('', include(router.urls)),
]