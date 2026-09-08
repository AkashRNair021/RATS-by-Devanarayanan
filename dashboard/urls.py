from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.redirect_by_role, name='redirect'),
    path('hr/', views.hr_dashboard, name='hr'),
    path('applicant/', views.applicant_dashboard, name='applicant'),
]
