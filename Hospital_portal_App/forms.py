# accounts/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import UserProfile,Doctor,Patient,Hospital,Appointment
import json

# class RegistrationForm(forms.ModelForm):
#     confirm_password = forms.CharField(widget=forms.PasswordInput)

#     class Meta:
#         model = User
#         fields = ['username', 'password']

#     def clean(self):
#         cleaned_data = super().clean()
#         password = cleaned_data.get("password")
#         confirm_password = cleaned_data.get("confirm_password")
        
#         if password != confirm_password:
#             raise forms.ValidationError("Passwords do not match.")


class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['role']


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialization', 'qualifications', 'years_of_experience', 'contact_number', 'email',
                  'hospital_name', 'hospital_address', 'availability_status']

    availability_status = forms.ChoiceField(choices=Doctor.AVAILABLE_CHOICES)


class DoctorAvailabilityForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['schedule']  # Only the schedule field for now

    def clean_schedule(self):
        schedule_data = self.cleaned_data['schedule']
        
        # Ensure the schedule is in valid JSON format
        try:
            # If the schedule is a string, convert it to a dictionary
            if isinstance(schedule_data, str):
                schedule_data = json.loads(schedule_data)
        except json.JSONDecodeError:
            raise forms.ValidationError("Invalid schedule format. Please provide valid JSON.")
        
        return schedule_data
    

    
# class PatientForm(forms.ModelForm):
#     class Meta:
#         model = Patient
#         fields = ['Fullname', 'date_of_birth', 'gender', 'phone_number', 'email', 'address', 'blood_type', 'medical_history', 'allergies']

#     def clean_phone_number(self):
#         phone_number = self.cleaned_data['phone_number']
#         if len(phone_number) < 10:
#             raise forms.ValidationError("Phone number must be at least 10 digits.")
#         return phone_number
    


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'Fullname', 'date_of_birth', 'gender', 'phone_number', 'email',
            'address', 'blood_type', 'medical_history', 'allergies'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'medical_history': forms.Textarea(attrs={'rows': 3}),
            'allergies': forms.Textarea(attrs={'rows': 3}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if len(phone_number) < 10:
            raise forms.ValidationError("Phone number must be at least 10 digits.")
        return phone_number
    


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['appointment_date', 'message']

        widgets = {
            'appointment_date': forms.TextInput(attrs={
                'placeholder': 'e.g. 2025-04-15 14:00',
                'class': 'form-control'
            }),
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optional message for the doctor'}),
        }

    def clean_appointment_date(self):
        appointment_date = self.cleaned_data.get('appointment_date')
        if not appointment_date:
            raise forms.ValidationError("Appointment date is required.")
        return appointment_date

class HospitalForm(forms.ModelForm):
    class Meta:
        model = Hospital
        fields = ['name', 'address', 'phone_number', 'email', 'emergency_services', 'has_pharmacy']




class DoctorAvailabilityForm(forms.Form):
    monday = forms.CharField(required=False)
    tuesday = forms.CharField(required=False)
    wednesday = forms.CharField(required=False)
    thursday = forms.CharField(required=False)
    friday = forms.CharField(required=False)
    saturday = forms.CharField(required=False)
    sunday = forms.CharField(required=False)



# from django import forms
# from .models import OfflineAppointment

# class OfflineAppointmentForm(forms.ModelForm):
#     class Meta:
#         model = OfflineAppointment
#         fields = [
#             'patient_name',
#             'patient_phone',
#             'doctor',
#             'appointment_date',
#             'appointment_time',
#             'disease',  # ✅ updated here
#             'status',
#         ]
#         widgets = {
#             'appointment_date': forms.DateInput(attrs={'type': 'date'}),
#             'appointment_time': forms.TimeInput(attrs={'type': 'time'}),
#         }



from django import forms
from .models import OfflineAppointment, Doctor


class OfflineAppointmentForm(forms.ModelForm):
    class Meta:
        model = OfflineAppointment
        fields = [
            'patient_name',
            'patient_phone',
            'doctor',
            'appointment_date',
            'appointment_time',
            'disease',
        ]
        widgets = {
            'appointment_date': forms.DateInput(attrs={'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'type': 'time'}),
            'disease': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super(OfflineAppointmentForm, self).__init__(*args, **kwargs)
        # Optional: Filter only available doctors
        self.fields['doctor'].queryset = Doctor.objects.filter(availability_status='available')
        self.fields['doctor'].label_from_instance = lambda obj: f"Dr. {obj.name} - {obj.specialization}"
