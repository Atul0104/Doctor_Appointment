# Hospital Portal

A Django-based web application for managing hospital appointments, doctor availability, and patient records.

## Features

- User registration and authentication for patients, doctors, and hospitals
- Doctor profile management with face recognition
- Appointment booking (online and offline)
- Hospital management
- Admin approval system
- Doctor availability scheduling

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd hospital-portal
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Apply migrations:
   ```
   python manage.py migrate
   ```

5. Create a superuser:
   ```
   python manage.py createsuperuser
   ```

6. Run the development server:
   ```
   python manage.py runserver
   ```

## Usage

- Access the application at `http://localhost:8000`
- Admin panel at `http://localhost:8000/admin`

## Project Structure

- `hospital_portal/`: Django project settings
- `Hospital_portal_App/`: Main application with models, views, and templates
- `Templates/`: HTML templates
- `media/`: Uploaded media files

## Technologies Used

- Django
- Python
- HTML/CSS/JavaScript
- SQLite (default database)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.