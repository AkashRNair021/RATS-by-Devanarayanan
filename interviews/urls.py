from django.urls import path
from . import views

app_name = 'interviews'

urlpatterns = [
    path('', views.interview_list, name='list'),
    path('schedule/<int:application_pk>/', views.schedule_interview, name='schedule'),
    path('<int:pk>/outcome/', views.update_outcome, name='update_outcome'),
]
