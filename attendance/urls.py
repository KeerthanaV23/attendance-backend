from django.urls import path
from . import views
urlpatterns = [
    path("login", views.login), path("today", views.today),
    path("checkin", views.checkin), path("checkout", views.checkout),
    path("tasks", views.tasks),
    path("admin/summary", views.summary), path("admin/students", views.create_student),
]
