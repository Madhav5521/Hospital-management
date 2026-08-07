# 🏥 Hospital Management System

A web-based **Hospital Management System** developed using **HTML, CSS, JavaScript, Python Flask, and SQLite**. The system is designed to simplify and manage essential hospital operations such as patient records, medical records, appointments, user management, and patient history through a user-friendly web interface.

## 📌 Project Overview

The Hospital Management System provides a centralized platform for managing hospital-related information digitally. It reduces the need for manual record keeping and makes it easier to store, retrieve, update, and manage patient and medical data.

The application follows a web-based architecture where the **Flask backend** handles application logic and database operations, while **HTML, CSS, and JavaScript** provide the frontend interface.

## ✨ Features

- 👤 Patient Management
  - Add and manage patient records
  - View patient information
  - Update patient details
  - Maintain patient history

- 🩺 Medical Record Management
  - Add new medical records
  - View medical records
  - Edit existing medical records
  - Maintain patient medical information

- 📅 Appointment Management
  - View appointment records
  - Update appointment information
  - Manage scheduled appointments

- 👥 User Management
  - Add new users
  - View registered users
  - Edit user information
  - Manage user records

- 🔐 Login System
  - User login interface
  - Authentication-based access to the system

- 📊 Dashboard
  - Centralized dashboard for accessing different hospital management modules
  - Easy navigation between system functionalities

- 🗄️ Database Management
  - Store hospital data using SQLite
  - Perform CRUD operations
  - Maintain structured patient, medical, appointment, and user records

- 🖥️ User-Friendly Interface
  - Clean web-based interface
  - Reusable base template
  - Easy navigation between different modules

## 🛠️ Technologies Used

### Frontend

- HTML5
- CSS3
- JavaScript

### Backend

- Python
- Flask

### Database

- SQLite
- SQL

### Development Tools

- Visual Studio Code
- Python Virtual Environment
- Git & GitHub

## 📂 Project Structure

```text
Hospital-Management-System/
│
├── app.py
│
├── templates/
│   ├── add_medical_record.html
│   ├── add_user.html
│   ├── base.html
│   ├── dashboard.html
│   ├── edit_medical_record.html
│   ├── edit_user.html
│   ├── index.html
│   ├── login.html
│   ├── medical_records.html
│   ├── patient_history.html
│   ├── update_appointment.html
│   ├── update_patient.html
│   ├── users.html
│   ├── view_appointments.html
│   ├── view_medical_record.html
│   └── view_patients.html
│
├── script.js
├── style.css
│
├── database.db
├── requirements.txt
│
└── README.md


Project Objectives

The main objectives of this project are:

To develop a web-based hospital management system.
To digitally manage patient information.
To maintain medical records efficiently.
To manage hospital appointments.
To provide user authentication and management.
To reduce dependency on manual record keeping.
To understand the integration of frontend, backend, and database technologies.
To implement CRUD operations using Flask and SQL.

                    ┌─────────────────┐
                    │      User       │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  Login / Index  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │    Dashboard    │
                    └────────┬────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
   ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
   │   Patients  │    │ Appointments│    │   Users     │
   └──────┬──────┘    └─────────────┘    └─────────────┘
          │
          ▼
   ┌─────────────┐
   │   Medical   │
   │   Records   │
   └──────┬──────┘
          │
          ▼
   ┌─────────────┐
   │   Patient   │
   │   History   │
   └─────────────┘

Future Enhancements

The project can be further enhanced by implementing:

🔑 Role-based authentication for Admin, Doctor, and Receptionist
📊 Advanced dashboard analytics
📧 Appointment email notifications
💊 Pharmacy management
🧪 Laboratory management
💳 Billing and payment management
📄 Medical report generation
🔒 Improved security
☁️ Cloud database deployment
📱 Improved mobile responsiveness
👨‍⚕️ Dedicated doctor dashboard

Author

Madhav M Binu

B.Tech Computer Science and Engineering
Specialization: Artificial Intelligence & Machine Learning

📄 License

This project was developed for educational and academic purposes.

