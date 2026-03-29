from django.urls import path
from . import views

urlpatterns = [
    path('add/<int:course_id>/', views.add_course, name='add_course'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('remove/<int:course_id>/', views.remove_course, name='remove_course'),
    path('register/', views.register, name='register'),
    path('registered-courses/', views.registered_courses, name='registered_courses'),
]