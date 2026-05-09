


from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    USER_ROLES = (
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('hospital', 'Hospital'),
    )

    USER_STATUS = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=USER_ROLES)
    status = models.CharField(max_length=20, choices=USER_STATUS, default='pending')
    face_image = models.ImageField(upload_to='doctor_faces/', null=True, blank=True)  # Store face image for authentication

    def __str__(self):
        return self.user.username




# class Doctor(models.Model):
#     AVAILABLE_CHOICES = [
#         ('available', 'Available'),
#         ('not_available', 'Not Available'),
#     ]

#     name = models.CharField(max_length=100)
#     specialization = models.CharField(max_length=100)
#     qualifications = models.TextField()
#     years_of_experience = models.IntegerField()
#     contact_number = models.CharField(max_length=15)
#     email = models.EmailField()
#     hospital_name = models.CharField(max_length=100)
#     hospital_address = models.CharField(max_length=255)
#     availability_status = models.CharField(max_length=15, choices=AVAILABLE_CHOICES, default='available')
    
#     def __str__(self):
#         return self.name


import json
class Doctor(models.Model):
    # Choices for availability status
    AVAILABLE_CHOICES = [
        ('available', 'Available'),
        ('not_available', 'Not Available'),
    ]
    
    # ForeignKey to link the doctor to a user
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doctor_profile')
    
    # Fields for doctor's personal information
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    qualifications = models.TextField()
    years_of_experience = models.IntegerField()
    contact_number = models.CharField(max_length=15)
    email = models.EmailField()
    hospital_name = models.CharField(max_length=100)
    hospital_address = models.CharField(max_length=255)
    
    # Availability status of the doctor
    availability_status = models.CharField(max_length=15, choices=AVAILABLE_CHOICES, default='available')
    
    # New field to store the doctor's availability schedule
    schedule = models.JSONField(default=dict)  # Example: {'monday': ['11:00-15:00'], 'wednesday': ['15:00-20:00'], 'sunday': ['all day']}
    
    def __str__(self):
        return self.name
    
    def update_schedule(self, new_schedule):
        """
        Method to update the doctor's availability schedule.
        new_schedule should be a dictionary like {'monday': ['11:00-15:00'], 'wednesday': ['15:00-20:00']}
        """
        self.schedule = new_schedule
        self.save()

    def get_availability(self):
        """
        Returns the current availability of the doctor in a JSON format for clarity.
        """
        return json.dumps(self.schedule)

from django.db import models

# class Patient(models.Model):
#     # Personal Information
#     Fullname = models.CharField(max_length=100)
#     date_of_birth = models.DateField()
#     gender = models.CharField(max_length=10)
#     phone_number = models.CharField(max_length=15)
#     email = models.EmailField()
#     address = models.TextField()

#     # Medical Information
#     blood_type = models.CharField(
#         max_length=5,
#         choices=[
#             ('A+', 'A+'), ('A-', 'A-'), 
#             ('B+', 'B+'), ('B-', 'B-'), 
#             ('AB+', 'AB+'), ('AB-', 'AB-'), 
#             ('O+', 'O+'), ('O-', 'O-')
#         ]
#     )
#     medical_history = models.TextField(blank=True, null=True)  # Detailed medical history
#     allergies = models.TextField(blank=True, null=True)  # List of allergies

#     # String representation for displaying the patient
#     def __str__(self):
#         return f"{self.first_name} {self.last_name}"


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient', null=True, blank=True)

    Fullname = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()
    blood_type = models.CharField(
        max_length=5,
        choices=[
            ('A+', 'A+'), ('A-', 'A-'), 
            ('B+', 'B+'), ('B-', 'B-'), 
            ('AB+', 'AB+'), ('AB-', 'AB-'), 
            ('O+', 'O+'), ('O-', 'O-')
        ]
    )
    medical_history = models.TextField(blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.Fullname
    


class Hospital(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField()
    phone_number = models.CharField(max_length=20)
    email = models.EmailField()
    emergency_services = models.BooleanField(default=False)
    has_pharmacy = models.BooleanField(default=False)
    
    def __str__(self):
        return self.name



class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    appointment_date = models.CharField(max_length=100)
    message = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Appointment for {self.patient.Fullname} with {self.doctor.name} on {self.appointment_date}"
    




from django.db import models
from django.utils import timezone
from .models import Doctor  # Assuming Doctor model exists

class OfflineAppointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    patient_name = models.CharField(max_length=100)
    patient_phone = models.CharField(max_length=15, blank=True, null=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    disease = models.CharField(max_length=255, blank=True, null=True)  # ✅ changed from reason to disease
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.patient_name} with Dr. {self.doctor.name} on {self.appointment_date} at {self.appointment_time}"


