from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    path('apply/<int:job_pk>/', views.apply_to_job, name='apply'),
    path('mine/', views.my_applications, name='my_applications'),
    path('<int:pk>/', views.application_detail, name='detail'),
    path('<int:pk>/withdraw/', views.withdraw_application, name='withdraw'),
    path('job/<int:job_pk>/applicants/', views.job_applicants, name='job_applicants'),
]
