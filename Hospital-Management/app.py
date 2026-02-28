# Hospital Management System - Main Application File
# Updated to allow public patient registration and appointment booking

from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
DB_NAME = "database.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            gender TEXT,
            address TEXT,
            phone TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT,
            doctor_name TEXT,
            date TEXT,
            time TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            full_name TEXT,
            email TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medical_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_name TEXT,
            diagnosis TEXT,
            treatment TEXT,
            prescription TEXT,
            notes TEXT,
            visit_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)
    
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    
    if user_count == 0:
        admin_password = generate_password_hash('admin123')
        cursor.execute("""
            INSERT INTO users (username, password_hash, role, full_name, email)
            VALUES (?, ?, ?, ?, ?)
        """, ('admin', admin_password, 'admin', 'System Administrator', 'admin@hospital.com'))
    
    conn.commit()
    conn.close()

init_db()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        if session.get('user_role') != 'admin':
            flash('Admin access required.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password_hash, role, full_name FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['user_role'] = user[3]
            session['full_name'] = user[4]
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM appointments")
    total_appointments = cursor.fetchone()[0]
    
    cursor.execute("SELECT * FROM appointments ORDER BY date DESC, time DESC LIMIT 5")
    recent_appointments = cursor.fetchall()
    
    conn.close()
    
    stats = {
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'total_doctors': 3,
        'recent_appointments': recent_appointments
    }
    
    return render_template('dashboard.html', stats=stats)

# ===== PUBLIC ROUTES (No login required) =====

@app.route('/')
def index():
    # Show the public homepage with registration and booking forms
    return render_template("index.html")

# Register patient - NOW PUBLIC (no login required)
@app.route('/register_patient', methods=['POST'])
def register_patient():
    name = request.form['name']
    age = request.form['age']
    gender = request.form['gender']
    address = request.form['address']
    phone = request.form['phone']

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO patients (name, age, gender, address, phone)
            VALUES (?, ?, ?, ?, ?)
        """, (name, age, gender, address, phone))
        conn.commit()
        conn.close()
        flash('Patient registered successfully! Our team will contact you soon.', 'success')
        return redirect(url_for('index'))
    except Exception as e:
        flash('Error registering patient: ' + str(e), 'error')
        return redirect(url_for('index'))

# Book appointment - NOW PUBLIC (no login required)
@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    patient_name = request.form['patient_name']
    doctor_name = request.form['doctor_name']
    date = request.form['date']
    time = request.form['time']

    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO appointments (patient_name, doctor_name, date, time)
            VALUES (?, ?, ?, ?)
        """, (patient_name, doctor_name, date, time))
        conn.commit()
        conn.close()
        flash('Appointment booked successfully! We will confirm your appointment soon.', 'success')
        return redirect(url_for('index'))
    except Exception as e:
        flash('Error booking appointment: ' + str(e), 'error')
        return redirect(url_for('index'))

# ===== PROTECTED ROUTES (Login required) =====

# User Management Routes
@app.route('/users')
@admin_required
def view_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role, full_name, email, created_at FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    conn.close()
    return render_template('users.html', users=users)

@app.route('/add_user', methods=['GET', 'POST'])
@admin_required
def add_user():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        full_name = request.form['full_name']
        email = request.form['email']
        
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            password_hash = generate_password_hash(password)
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, full_name, email)
                VALUES (?, ?, ?, ?, ?)
            """, (username, password_hash, role, full_name, email))
            conn.commit()
            conn.close()
            flash('User created successfully!', 'success')
            return redirect(url_for('view_users'))
        except sqlite3.IntegrityError:
            flash('Username already exists!', 'error')
        except Exception as e:
            flash('Error creating user: ' + str(e), 'error')
    
    return render_template('add_user.html')

@app.route('/edit_user/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_user(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if request.method == 'POST':
        username = request.form['username']
        role = request.form['role']
        full_name = request.form['full_name']
        email = request.form['email']
        password = request.form.get('password')
        
        try:
            if password:
                password_hash = generate_password_hash(password)
                cursor.execute("""
                    UPDATE users SET username=?, password_hash=?, role=?, full_name=?, email=?
                    WHERE id=?
                """, (username, password_hash, role, full_name, email, id))
            else:
                cursor.execute("""
                    UPDATE users SET username=?, role=?, full_name=?, email=?
                    WHERE id=?
                """, (username, role, full_name, email, id))
            
            conn.commit()
            conn.close()
            flash('User updated successfully!', 'success')
            return redirect(url_for('view_users'))
        except Exception as e:
            flash('Error updating user: ' + str(e), 'error')
    
    cursor.execute("SELECT id, username, role, full_name, email FROM users WHERE id=?", (id,))
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        flash('User not found!', 'error')
        return redirect(url_for('view_users'))
    
    return render_template('edit_user.html', user=user)

@app.route('/delete_user/<int:id>')
@admin_required
def delete_user(id):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE id=?", (id,))
        conn.commit()
        conn.close()
        flash('User deleted successfully!', 'success')
    except Exception as e:
        flash('Error deleting user: ' + str(e), 'error')
    
    return redirect(url_for('view_users'))

# Medical Records Routes
@app.route('/medical_records')
@login_required
def view_medical_records():
    search = request.args.get('search', '')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if search:
        cursor.execute("""
            SELECT mr.*, p.name as patient_name 
            FROM medical_records mr 
            JOIN patients p ON mr.patient_id = p.id 
            WHERE p.name LIKE ? OR mr.doctor_name LIKE ? OR mr.diagnosis LIKE ?
            ORDER BY mr.visit_date DESC
        """, (f'%{search}%', f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("""
            SELECT mr.*, p.name as patient_name 
            FROM medical_records mr 
            JOIN patients p ON mr.patient_id = p.id 
            ORDER BY mr.visit_date DESC
        """)
    
    records = cursor.fetchall()
    conn.close()
    return render_template('medical_records.html', records=records, search=search)

@app.route('/add_medical_record', methods=['GET', 'POST'])
@login_required
def add_medical_record():
    if request.method == 'POST':
        patient_id = request.form['patient_id']
        doctor_name = request.form['doctor_name']
        diagnosis = request.form['diagnosis']
        treatment = request.form['treatment']
        prescription = request.form['prescription']
        notes = request.form['notes']
        visit_date = request.form['visit_date']
        
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO medical_records (patient_id, doctor_name, diagnosis, treatment, prescription, notes, visit_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (patient_id, doctor_name, diagnosis, treatment, prescription, notes, visit_date))
            conn.commit()
            conn.close()
            flash('Medical record added successfully!', 'success')
            return redirect(url_for('view_medical_records'))
        except Exception as e:
            flash('Error adding medical record: ' + str(e), 'error')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM patients ORDER BY name")
    patients = cursor.fetchall()
    conn.close()
    
    return render_template('add_medical_record.html', patients=patients)

@app.route('/view_medical_record/<int:id>')
@login_required
def view_medical_record(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT mr.*, p.name as patient_name 
        FROM medical_records mr 
        JOIN patients p ON mr.patient_id = p.id 
        WHERE mr.id=?
    """, (id,))
    record = cursor.fetchone()
    conn.close()
    
    if not record:
        flash('Medical record not found!', 'error')
        return redirect(url_for('view_medical_records'))
    
    return render_template('view_medical_record.html', record=record)

@app.route('/edit_medical_record/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_medical_record(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if request.method == 'POST':
        patient_id = request.form['patient_id']
        doctor_name = request.form['doctor_name']
        diagnosis = request.form['diagnosis']
        treatment = request.form['treatment']
        prescription = request.form['prescription']
        notes = request.form['notes']
        visit_date = request.form['visit_date']
        
        try:
            cursor.execute("""
                UPDATE medical_records 
                SET patient_id=?, doctor_name=?, diagnosis=?, treatment=?, prescription=?, notes=?, visit_date=?
                WHERE id=?
            """, (patient_id, doctor_name, diagnosis, treatment, prescription, notes, visit_date, id))
            conn.commit()
            conn.close()
            flash('Medical record updated successfully!', 'success')
            return redirect(url_for('view_medical_records'))
        except Exception as e:
            flash('Error updating medical record: ' + str(e), 'error')
    
    cursor.execute("SELECT * FROM medical_records WHERE id=?", (id,))
    record = cursor.fetchone()
    
    cursor.execute("SELECT id, name FROM patients ORDER BY name")
    patients = cursor.fetchall()
    conn.close()
    
    if not record:
        flash('Medical record not found!', 'error')
        return redirect(url_for('view_medical_records'))
    
    return render_template('edit_medical_record.html', record=record, patients=patients)

@app.route('/delete_medical_record/<int:id>')
@login_required
def delete_medical_record(id):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM medical_records WHERE id=?", (id,))
        conn.commit()
        conn.close()
        flash('Medical record deleted successfully!', 'success')
    except Exception as e:
        flash('Error deleting medical record: ' + str(e), 'error')
    
    return redirect(url_for('view_medical_records'))

@app.route('/patient_history/<int:patient_id>')
@login_required
def patient_history(patient_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM patients WHERE id=?", (patient_id,))
    patient = cursor.fetchone()
    
    cursor.execute("""
        SELECT * FROM medical_records 
        WHERE patient_id=? 
        ORDER BY visit_date DESC
    """, (patient_id,))
    records = cursor.fetchall()
    conn.close()
    
    if not patient:
        flash('Patient not found!', 'error')
        return redirect(url_for('view_patients'))
    
    return render_template('patient_history.html', patient=patient, records=records)

# View patients
@app.route('/view_patients')
@login_required
def view_patients():
    search = request.args.get('search', '')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if search:
        cursor.execute("SELECT * FROM patients WHERE name LIKE ? OR phone LIKE ? ORDER BY name", (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("SELECT * FROM patients ORDER BY name")
    
    patients = cursor.fetchall()
    conn.close()
    return render_template("view_patients.html", patients=patients, search=search)

# Update patient
@app.route('/update_patient/<int:id>', methods=['GET', 'POST'])
@login_required
def update_patient(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        address = request.form['address']
        phone = request.form['phone']
        try:
            cursor.execute("""
                UPDATE patients
                SET name=?, age=?, gender=?, address=?, phone=?
                WHERE id=?
            """, (name, age, gender, address, phone, id))
            conn.commit()
            conn.close()
            flash('Patient updated successfully!', 'success')
            return redirect(url_for('view_patients'))
        except Exception as e:
            flash('Error updating patient: ' + str(e), 'error')
            return redirect(url_for('view_patients'))
    cursor.execute("SELECT * FROM patients WHERE id=?", (id,))
    patient = cursor.fetchone()
    conn.close()
    return render_template("update_patient.html", patient=patient)

# Delete patient
@app.route('/delete_patient/<int:id>')
@login_required
def delete_patient(id):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM patients WHERE id=?", (id,))
        conn.commit()
        conn.close()
        flash('Patient deleted successfully!', 'success')
    except Exception as e:
        flash('Error deleting patient: ' + str(e), 'error')
    return redirect(url_for('view_patients'))

# View appointments
@app.route('/view_appointments')
@login_required
def view_appointments():
    search = request.args.get('search', '')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if search:
        cursor.execute("SELECT * FROM appointments WHERE patient_name LIKE ? OR doctor_name LIKE ? ORDER BY date DESC, time DESC", (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("SELECT * FROM appointments ORDER BY date DESC, time DESC")
    
    appointments = cursor.fetchall()
    conn.close()
    return render_template("view_appointments.html", appointments=appointments, search=search)

# Update appointment
@app.route('/update_appointment/<int:id>', methods=['GET', 'POST'])
@login_required
def update_appointment(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if request.method == 'POST':
        patient_name = request.form['patient_name']
        doctor_name = request.form['doctor_name']
        date = request.form['date']
        time = request.form['time']
        try:
            cursor.execute("""
                UPDATE appointments
                SET patient_name=?, doctor_name=?, date=?, time=?
                WHERE id=?
            """, (patient_name, doctor_name, date, time, id))
            conn.commit()
            conn.close()
            flash('Appointment updated successfully!', 'success')
            return redirect(url_for('view_appointments'))
        except Exception as e:
            flash('Error updating appointment: ' + str(e), 'error')
            return redirect(url_for('view_appointments'))
    cursor.execute("SELECT * FROM appointments WHERE id=?", (id,))
    appointment = cursor.fetchone()
    conn.close()
    return render_template("update_appointment.html", appointment=appointment)

# Delete appointment
@app.route('/delete_appointment/<int:id>')
@login_required
def delete_appointment(id):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM appointments WHERE id=?", (id,))
        conn.commit()
        conn.close()
        flash('Appointment deleted successfully!', 'success')
    except Exception as e:
        flash('Error deleting appointment: ' + str(e), 'error')
    return redirect(url_for('view_appointments'))

if __name__ == "__main__":
    app.run(debug=True)