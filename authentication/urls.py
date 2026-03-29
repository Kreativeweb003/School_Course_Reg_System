from django.urls import path
from . import views

urlpatterns = [
    path('', views.login, name='login'),
    path('student_register/', views.student_register, name='student_register'),
    path('logout/', views.logout_view, name='logout')
]