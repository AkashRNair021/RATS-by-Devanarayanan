from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('', views.job_list, name='list'),
    path('manage/', views.job_manage_list, name='manage_list'),
    path('manage/new/', views.job_create, name='create'),
    path('manage/<int:pk>/edit/', views.job_update, name='update'),
    path('manage/<int:pk>/delete/', views.job_delete, name='delete'),
    path('<int:pk>/', views.job_detail, name='detail'),
]
