
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate
from django.http import HttpResponse
from .forms import RegistrationForm, UserProfileForm,DoctorProfileForm,HospitalForm,PatientForm
from .models import UserProfile,Doctor,Hospital,Appointment,Patient
from django.contrib import messages
import cv2
import os
from django.conf import settings
from django.contrib.auth.decorators import login_required
import cv2
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login
from .models import UserProfile
import numpy as np

# Home View
def home(request):
    return render(request, "home.html")


import os
import cv2
from django.conf import settings
import numpy as np

def capture_face_for_doctor(user):
    if not user:
        print("User is None, cannot capture face.")
        return

    # Directory to save the captured grayscale face images
    save_dir = os.path.join(settings.MEDIA_ROOT, 'doctor_faces')
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    # Load Haar Cascade for face detection
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    if face_cascade.empty():
        print("Error: Could not load Haar cascade classifier.")
        return

    # Start webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    face_counter = 1
    while face_counter <= 40:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

            # Crop grayscale face
            face_img = gray[y:y + h, x:x + w]
            face_img_resized = cv2.resize(face_img, (100, 100))

            if face_img_resized is not None and face_img_resized.shape[0] > 0 and face_img_resized.shape[1] > 0:
                face_filename = f"face.{user.id}.{face_counter}.jpg"
                captured_image_path = os.path.join(save_dir, face_filename)
                cv2.imwrite(captured_image_path, face_img_resized)
                print(f"Captured grayscale face: {captured_image_path}")
                face_counter += 1

        cv2.imshow("Capture Face", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    # Train the model after capturing
    update_training_model(save_dir)
    print(f"Captured {face_counter - 1} grayscale faces for user {user.username} at {save_dir}")


import os
import cv2
import numpy as np
from django.conf import settings

def update_training_model(save_dir):
    training_model_path = os.path.join(settings.BASE_DIR, 'trainingdata.yml')

    faces = []
    labels = []

    # Load or create LBPH recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    if os.path.exists(training_model_path):
        recognizer.read(training_model_path)
        print(f"Loaded existing model from {training_model_path}")
    else:
        print("No existing model found, creating a new one.")

    # Load all grayscale images from save_dir
    for filename in os.listdir(save_dir):
        img_path = os.path.join(save_dir, filename)

        if filename.endswith('.jpg'):
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)

            if img is not None and img.shape[0] > 0 and img.shape[1] > 0:
                try:
                    user_id = int(filename.split('.')[1])
                    faces.append(img)
                    labels.append(user_id)
                except ValueError:
                    print(f"Skipping invalid filename format: {filename}")
                    continue

    if len(faces) < 1:
        print("Not enough valid face images to train.")
        return

    faces = np.array(faces)
    labels = np.array(labels)

    # Ensure consistent shape
    if len(set(face.shape for face in faces)) > 1:
        print("Error: Not all faces have the same shape!")
        return

    recognizer.train(faces, labels)
    recognizer.save(training_model_path)
    print(f"Training completed and model saved in {training_model_path}")




def register(request):
    if request.method == 'POST':
        user_form = RegistrationForm(request.POST)
        profile_form = UserProfileForm(request.POST)

        if user_form.is_valid() and profile_form.is_valid():
            # Create the user and save it
            user = user_form.save(commit=False)
            user.set_password(user.password)  # Securely set password
            user.save()

            # Create the profile and associate with user
            profile = profile_form.save(commit=False)
            profile.user = user

            # Default status = pending for doctor/hospital
            if profile.role in ['doctor', 'hospital']:
                profile.status = 'pending'

            profile.save()

            # If doctor: capture face, then redirect to admin approval
            if profile.role == 'doctor':
                capture_face_for_doctor(user)
                messages.success(request, "Face capture successful! Your images have been saved. Please wait for admin approval.")
                return redirect('admin_login')  # Redirect to admin login or approval wait page

            # If hospital: no face capture, just wait for approval
            elif profile.role == 'hospital':
                messages.success(request, "Registration successful! Please wait for admin approval.")
                return redirect('admin_login')

            # If patient: login and redirect to patient dashboard/login
            elif profile.role == 'patient':
                login(request, user)
                return redirect('patient_login')

    else:
        user_form = RegistrationForm()
        profile_form = UserProfileForm()

    return render(request, 'register.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })





from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.http import HttpResponse
from django.conf import settings
from .models import User, UserProfile

import cv2
import numpy as np
import os


def authenticate_face(request):
    model_path = os.path.join(settings.BASE_DIR, 'trainingdata.yml')
    
    if not os.path.exists(model_path):
        return HttpResponse("Training model not found!")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(model_path)

    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        return HttpResponse("Failed to capture image from webcam.")

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    if len(faces) == 0:
        return HttpResponse("No face detected. Please try again.")

    for (x, y, w, h) in faces:
        face = gray[y:y+h, x:x+w]
        face_resized = cv2.resize(face, (100, 100))
        face_resized = cv2.equalizeHist(face_resized)

        blur = cv2.Laplacian(face_resized, cv2.CV_64F).var()
        if blur < 50:
            print("Skipped blurry face during authentication.")
            continue

        label, confidence = recognizer.predict(face_resized)
        print(f"[DEBUG] Predicted label: {label}, Confidence: {confidence:.2f}")

        if confidence < 70:
            try:
                user = User.objects.get(id=label)
                profile = UserProfile.objects.get(user=user)

                if profile.role == "doctor":
                    if profile.status == "approved":
                        login(request, user)
                        return redirect('doctor_dashboard')  # Make sure this URL exists
                    else:
                        return HttpResponse("Your doctor account is not yet approved.")
                else:
                    return HttpResponse("Only doctors can log in using face recognition.")
            except (User.DoesNotExist, UserProfile.DoesNotExist):
                return HttpResponse("User or profile not found. Authentication failed.")
        else:
            return HttpResponse(f"Face not recognized (confidence: {confidence:.2f}). Try again.")

    return HttpResponse("Authentication failed: No valid face matched.")



def doctor_login(request):
    return render(request, 'doctor_login.html')





# Admin Approval View (Admin to approve or reject doctor/hospital registration)
def admin_approval(request):
    if not request.user.is_staff:  # Only admin can approve
        return redirect('home')  # Redirect to home if user is not admin
    
    profiles = UserProfile.objects.filter(status='pending')
    if request.method == 'POST':
        profile_id = request.POST.get('profile_id')
        action = request.POST.get('action')  # 'approve' or 'reject'

        profile = UserProfile.objects.get(id=profile_id)
        if action == 'approve':
            profile.status = 'approved'
            profile.save()
        elif action == 'reject':
            profile.status = 'rejected'
            profile.save()

        return redirect('admin_approval')  # Refresh the approval page

    return render(request, 'admin_approval.html', {'profiles': profiles})


def doctor_dashboard(request):
    return render(request, 'doctor_dashboard.html')






































@login_required
def approve_or_reject(request, user_id, action):
    if not request.user.is_staff:
        return HttpResponse("You are not authorized to approve or reject users.")
    
    try:
        profile = UserProfile.objects.get(user_id=user_id)
    except UserProfile.DoesNotExist:
        return HttpResponse("User not found.")
    
    if action == 'approve':
        profile.status = 'approved'
        profile.save()

        # Redirect based on role after approval
        if profile.role == 'doctor':
            return redirect('doctor_login')     # Redirects to doctor login page
        elif profile.role == 'hospital':
            return redirect('hospital_login')   # Redirects to hospital login page

    elif action == 'reject':
        profile.status = 'rejected'
        profile.save()
        return redirect('admin_dashboard')  # After rejection, stay in admin panel

    return HttpResponse("Invalid action.")


# @login_required
# def admin_dashboard(request):
#     if request.user.is_staff:
#         # Get only doctor and hospital users whose status is pending
#         users = UserProfile.objects.filter(status='pending', role__in=['doctor', 'hospital'])
#         return render(request, 'admin_dashboard.html', {'users': users})
#     else:
#         return HttpResponse("You are not authorized to view this page.")


@login_required
def admin_dashboard(request):
    if request.user.is_staff:
        # Get only doctor and hospital users whose status is pending
        pending_users = UserProfile.objects.filter(status='pending', role__in=['doctor', 'hospital'])

        # Fetch all doctors, hospitals, and patients
        doctors = Doctor.objects.all()
        hospitals = Hospital.objects.all()
        patients = Patient.objects.all()

        # Render the admin dashboard with these details
        return render(request, 'admin_dashboard.html', {
            'pending_users': pending_users,
            'doctors': doctors,
            'hospitals': hospitals,
            'patients': patients,
        })
    else:
        return HttpResponse("You are not authorized to view this page.")

# Admin Login View
def admin_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Authenticate the user
        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:  # Ensure it's an admin
            login(request, user)
            return redirect('admin_dashboard')  # Redirect to the admin dashboard after login
        else:
            # Invalid login or user is not an admin
            return HttpResponse("Invalid credentials or you are not authorized to access this page.", status=403)

    return render(request, 'admin_login.html')  # Show the login form if it's a GET request



def patient_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Authenticate the user
        user = authenticate(request, username=username, password=password)

        if user is not None and user.userprofile.role == 'patient':  # Ensure the user is a patient
            login(request, user)
            return redirect('patient_dashboard')  # Redirect to a patient dashboard after login
        else:
            return HttpResponse("Invalid credentials or you are not authorized to access this page.", status=403)

    return render(request, 'patient_login.html') 


def hospital_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Authenticate the user
        user = authenticate(request, username=username, password=password)

        if user is not None and user.userprofile.role == 'hospital':  # Ensure it's a hospital
            login(request, user)
            return redirect('hospital_dashboard')  # Redirect to hospital dashboard
        else:
            return HttpResponse("Invalid credentials or you are not authorized to access this page.", status=403)

    return render(request, 'hospital_login.html')  # Show login form if GET request


# @login_required
def hospital_dashboard(request):
    
        # Fetch hospital-specific data if needed, e.g., appointments, requests, etc.
        return render(request, 'hospital_dashboard.html')
      # Redirect if the user is not a hospital





@login_required
def doctor_dashboard(request):
    user = request.user

    try:
        doctor = Doctor.objects.get(user=user)
        name = doctor.name  # Doctor's full name from Doctor model
    except Doctor.DoesNotExist:
        name = user.get_full_name() or user.username  # Fallback

    context = {
        'doctor_name': name
    }

    return render(request, "doctor_dashboard.html", context)



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.core.mail import send_mail
from .models import Appointment, OfflineAppointment, Doctor


@login_required
def doctor_appointments(request):
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        return HttpResponse("Doctor profile not found. Please create a profile.", status=404)

    # Handle Accept/Reject for online appointment
    if request.method == 'POST':
        appointment_type = request.POST.get('appointment_type')
        appointment_id = request.POST.get('appointment_id')
        action = request.POST.get('action')

        if appointment_type == 'online':
            appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
        elif appointment_type == 'offline':
            appointment = get_object_or_404(OfflineAppointment, id=appointment_id, doctor=doctor)
        else:
            return HttpResponse("Invalid appointment type", status=400)

        if action == 'accept':
            appointment.status = 'accepted' if appointment_type == 'online' else 'confirmed'
            subject = "Appointment Confirmed"
            message = f"Dear {appointment.patient.Fullname if appointment_type == 'online' else appointment.patient_name},\n\nYour appointment with Dr. {doctor.name} on {appointment.appointment_date} has been confirmed."
        else:
            appointment.status = 'rejected' if appointment_type == 'online' else 'cancelled'
            subject = "Appointment Rejected"
            message = f"Dear {appointment.patient.Fullname if appointment_type == 'online' else appointment.patient_name},\n\nUnfortunately, your appointment with Dr. {doctor.name} on {appointment.appointment_date} has been declined."

        appointment.save()

        if appointment_type == 'online':
            send_mail(
                subject,
                message,
                'hospital@example.com',
                [appointment.patient.email],
                fail_silently=True,
            )

        return redirect('doctor_appointments')

    online_appointments = Appointment.objects.filter(doctor=doctor)
    offline_appointments = OfflineAppointment.objects.filter(doctor=doctor)

    return render(request, 'doctor_appointments.html', {
        'appointments': online_appointments,
        'offline_appointments': offline_appointments
    })



@login_required
def create_doctor_profile(request):
    if request.method == 'POST':
        form = DoctorProfileForm(request.POST)
        if form.is_valid():
            doctor = form.save(commit=False)
            doctor.user = request.user  # Linking the doctor profile with the logged-in user
            doctor.save()

            # Redirect to the doctor profile view after creation
            return redirect('view_doctor_profile')
    else:
        form = DoctorProfileForm()

    return render(request, 'create_doctor_profile.html', {'form': form})


@login_required
def view_doctor_profile(request):
    try:
        # Get the doctor profile associated with the logged-in user
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        doctor = None

    # Handle form for updating availability
    if request.method == 'POST':
        availability_form = DoctorAvailabilityForm(request.POST, instance=doctor)
        if availability_form.is_valid():
            availability_form.save()
            return redirect('view_doctor_profile')  # After saving the schedule, redirect back

    else:
        availability_form = DoctorAvailabilityForm(instance=doctor)

    return render(request, 'view_doctor_profile.html', {
        'doctor': doctor,
        'availability_form': availability_form
    })


from django.contrib import messages


@login_required
def create_patient_profile(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            try:
                # Create the patient object, but don't save yet
                patient = form.save(commit=False)
                # Link to the currently logged-in user
                patient.user = request.user
                patient.save()
                
                messages.success(request, "Patient profile created successfully!")
                return redirect('view_patient', patient_id=patient.id)
            except Exception as e:
                messages.error(request, f"Error saving the data: {str(e)}")
        else:
            messages.error(request, "There was an error in your form. Please try again.")
    else:
        form = PatientForm()

    return render(request, 'create_patient_profile.html', {'form': form})



# View to list all patients
from django.shortcuts import render, get_object_or_404
def view_patient(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)  # Fetch patient by ID
    return render(request, 'view_patient.html', {'patient': patient})

# View to update a patient's profile
def update_patient(request, patient_id):
    patient = Patient.objects.get(id=patient_id)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('view_patients')  # Redirect to the list of patients after updating
    else:
        form = PatientForm(instance=patient)
    return render(request, 'update_patient.html', {'form': form, 'patient': patient})






def hospital_list(request):
    hospitals = Hospital.objects.all()
    return render(request, 'hospital/hospital_list.html', {'hospitals': hospitals})

# View to create or update a hospital profile
def create_hospital_profile(request):
    if request.method == 'POST':
        form = HospitalForm(request.POST)
        if form.is_valid():
            # You can save the form to the database
            form.save()
            messages.success(request, 'Hospital profile created successfully!')
            return redirect('create_hospital_profile')  # Redirect after POST
        else:
            messages.error(request, 'There was an error with your form.')
    else:
        form = HospitalForm()

    return render(request, 'hospital_form.html', {'form': form})


from django.db.models import Q
def search_hospital(request):
    query = request.GET.get('q', '')  # Get the search query from the request
    hospitals = Hospital.objects.all()

    if query:
        # Search for hospitals by name (you can expand this to search by other fields if needed)
        hospitals = hospitals.filter(
            Q(name__icontains=query)  # case-insensitive search for hospital name
        )

    return render(request, 'search_hospital.html', {'hospitals': hospitals, 'query': query})


from django.http import Http404




def view_doctors(request):
    doctors = Doctor.objects.all()
    return render(request, 'view_doctors.html', {'doctors': doctors})






from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from .models import Doctor, Patient, Appointment



from django.utils.html import strip_tags



# @login_required
# def patient_dashboard(request):
#     patient = Patient.objects.get(user=request.user)
#     doctors = Doctor.objects.filter(availability_status='available')  # Show available doctors only

#     context = {
#         'patient': patient,
#         'doctors': doctors
#     }
#     return render(request, 'patient_dashboard.html', context)


@login_required
def patient_dashboard(request):
    # patient = Patient.objects.get(user=request.user)
    doctors = Doctor.objects.filter(availability_status='available')  # Show available doctors only

    context = {
        # 'patient': patient,
        'doctors': doctors
    }
    return render(request, 'patient_dashboard.html', context)

@login_required
def book_appointment(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    patient = get_object_or_404(Patient, user=request.user)
    schedule = doctor.schedule

    if request.method == 'POST':
        appointment_date = request.POST.get('appointment_date')
        message = request.POST.get('message', '')

        # Save appointment
        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=appointment_date,
            message=message
        )

        # ✅ Instead of redirecting, show confirmation screen
        return render(request, 'appointment_confirmation.html', {
            'patient': patient,
            'doctor': doctor,
            'appointment': appointment
        })

    # GET method – show the booking form
    return render(request, 'book_appointment.html', {
        'doctor': doctor,
        'schedule_json': json.dumps(schedule),
        'form': {},  # Optional, if you're not using Django forms
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Doctor
from .forms import DoctorProfileForm, DoctorAvailabilityForm
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import json




def create_doctor_profile(request):
    # Check if the user is authenticated
    if not request.user.is_authenticated:
        # If the user is not logged in, return a response or redirect to login
        return HttpResponse("You must be logged in to create a doctor profile.", status=403)

    # Handle form submission
    if request.method == 'POST':
        form = DoctorProfileForm(request.POST)
        if form.is_valid():
            doctor = form.save(commit=False)
            doctor.user = request.user  # Linking the doctor profile with the logged-in user
            doctor.save()
            return redirect('view_doctor_profile')  # Redirect to the doctor's profile or wherever needed
    else:
        form = DoctorProfileForm()

    return render(request, 'create_doctor_profile.html', {'form': form})

# View for viewing a doctor's profile
# @login_required
def view_doctor_profile(request):
    try:
        # Fetch the doctor's profile linked to the logged-in user
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        # If the doctor profile does not exist, we set doctor to None (or can show an error message)
        doctor = None
        # Optionally, you can show an error or redirect to a profile creation page.
    
    return render(request, 'view_doctor_profile.html', {'doctor': doctor})

# API View for Updating Doctor's Availability
@login_required
def doctor_availability(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)

    if request.method == 'POST':
        form = DoctorAvailabilityForm(request.POST)
        if form.is_valid():
            schedule = {
                'monday': [form.cleaned_data.get('monday')] if form.cleaned_data.get('monday') else [],
                'tuesday': [form.cleaned_data.get('tuesday')] if form.cleaned_data.get('tuesday') else [],
                'wednesday': [form.cleaned_data.get('wednesday')] if form.cleaned_data.get('wednesday') else [],
                'thursday': [form.cleaned_data.get('thursday')] if form.cleaned_data.get('thursday') else [],
                'friday': [form.cleaned_data.get('friday')] if form.cleaned_data.get('friday') else [],
                'saturday': [form.cleaned_data.get('saturday')] if form.cleaned_data.get('saturday') else [],
                'sunday': [form.cleaned_data.get('sunday')] if form.cleaned_data.get('sunday') else [],
            }
            doctor.schedule = schedule
            doctor.save()
            messages.success(request, 'Availability updated successfully.')
            return redirect('view_doctor_profile')
    else:
        form = DoctorAvailabilityForm(initial={
            'monday': doctor.schedule.get('monday', [''])[0] if doctor.schedule.get('monday') else '',
            'tuesday': doctor.schedule.get('tuesday', [''])[0] if doctor.schedule.get('tuesday') else '',
            'wednesday': doctor.schedule.get('wednesday', [''])[0] if doctor.schedule.get('wednesday') else '',
            'thursday': doctor.schedule.get('thursday', [''])[0] if doctor.schedule.get('thursday') else '',
            'friday': doctor.schedule.get('friday', [''])[0] if doctor.schedule.get('friday') else '',
            'saturday': doctor.schedule.get('saturday', [''])[0] if doctor.schedule.get('saturday') else '',
            'sunday': doctor.schedule.get('sunday', [''])[0] if doctor.schedule.get('sunday') else '',
        })

    return render(request, 'availability.html', {'form': form, 'doctor': doctor})


@api_view(['PATCH'])
def update_doctor_availability(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    
    if 'schedule' not in request.data:
        return Response({'error': 'Schedule is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        new_schedule = json.loads(request.data['schedule'])  # Schedule should be in JSON format
    except json.JSONDecodeError:
        return Response({'error': 'Invalid schedule format. Please provide valid JSON.'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Save the new schedule
    doctor.schedule = new_schedule
    doctor.save()
    
    # Return success response with the updated doctor details
    return Response({
        'message': 'Availability updated successfully',
        'doctor': {
            'id': doctor.id,
            'name': doctor.name,
            'schedule': doctor.schedule,
        }
    }, status=status.HTTP_200_OK)







from .forms import OfflineAppointmentForm  # Assuming you have a form for this model
from .models import OfflineAppointment  # Assuming the model you created for offline appointments

# View to handle offline appointment booking
def book_offline_appointment(request):
    if request.method == 'POST':
        form = OfflineAppointmentForm(request.POST)
        
        if form.is_valid():
            # Save the offline appointment form data
            appointment=form.save()

            # Add a success message to notify the staff that the appointment was booked successfully
            messages.success(request, 'Offline appointment booked successfully!')
            return render(request, 'offline_appointment_success.html', {'appointment': appointment})  # Redirect to the same page or elsewhere after booking
    else:
        # Display the form when the page is loaded
        form = OfflineAppointmentForm()

    # Return the rendered page with the form
    return render(request, 'book_offline_appointment.html', {'form': form})

from django.contrib.auth import logout
def custom_logout(request):
    logout(request)  # Django's built-in logout function
    return redirect('home') 


