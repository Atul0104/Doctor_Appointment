# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('',views.home,name="home"),
    path('register/', views.register, name='register'),
    path('admin/approval/', views.admin_approval, name='admin_approval'),
    path('admin/approve/<int:user_id>/<str:action>/', views.approve_or_reject, name='approve_user'),



    path('admin_login/', views.admin_login, name='admin_login'),  # Custom login view
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),  # Admin dashboard after login
    path('admin_approve_or_reject/<int:user_id>/<str:action>/', views.approve_or_reject, name='approve_or_reject'),



    path('patient_login/', views.patient_login, name='patient_login'),
    path('patient_dashboard/', views.patient_dashboard, name='patient_dashboard'),
    

    path('hospital_login/', views.hospital_login, name='hospital_login'),  # Hospital login
    path('hospital_dashboard/', views.hospital_dashboard, name='hospital_dashboard'), 
    path('create_hospital_profile/', views.create_hospital_profile, name='create_hospital_profile'),



    path('doctor_dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('doctor_login/', views.doctor_login, name='doctor_login'),
    path('authenticate_face/', views.authenticate_face, name='authenticate_face'),

    # URL for the face authentication endpoint
    


    path('create_doctor_profile/', views.create_doctor_profile, name='create_doctor_profile'),
    path('view_doctor_profile/', views.view_doctor_profile, name='view_doctor_profile'),
    path('update-availability/<int:doctor_id>/', views.update_doctor_availability, name='update_doctor_availability'),

    path('availability/<int:doctor_id>/', views.doctor_availability, name='doctor_availability'),  # Route for editing availability
    path('update_availability/<int:doctor_id>/', views.update_doctor_availability, name='update_doctor_availability'),  # API to update availability





    path('create_patient_profile/', views.create_patient_profile, name='create_patient_profile'),
    path('view_patient/<int:patient_id>/', views.view_patient, name='view_patient'),
    path('update/<int:patient_id>/', views.update_patient, name='update_patient'),
    path('search_hospital/', views.search_hospital, name='search_hospital'),

    path('view_doctors/', views.view_doctors, name='view_doctors'),


    path('book_appointment/<int:doctor_id>/', views.book_appointment, name='book_appointment'),
    


    path('doctor_appointments/', views.doctor_appointments, name='doctor_appointments'),



    path('book_offline_appointment/',views.book_offline_appointment,name="book_offline_appointment"),
    path('logout/', views.custom_logout, name='logout'),
    











]
