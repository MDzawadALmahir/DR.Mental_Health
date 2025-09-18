from flask import Flask, request, render_template, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import os
import random
from datetime import datetime

app = Flask(__name__)

# Secret key for sessions
app.secret_key = os.urandom(24)

# MySQL configurations
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'mentalHealth'

mysql = MySQL(app)

# Inspirational quotes
inspirational_quotes = [
    "The secret of getting ahead is getting started.",
    "It's not whether you get knocked down, it's whether you get up.",
    "Your limitation is only your imagination.",
    "The best way to predict the future is to create it.",
    "You are never too old to set another goal or to dream a new dream.",
    "The only way to do great work is to love what you do.",
    "Believe you can and you're halfway there.",
    "Act as if what you do makes a difference. It does.",
    "Success is not final, failure is not fatal: it is the courage to continue that counts.",
    "Never bend your head. Always hold it high. Look the world straight in the eye.",
    "What you get by achieving your goals is not as important as what you become by achieving your goals.",
    "Believe in yourself. You are braver than you think, more talented than you know, and capable of more than you imagine.",
    "I can't change the direction of the wind, but I can adjust my sails to always reach my destination.",
    "Perfection is not attainable, but if we chase perfection we can catch excellence.",
    "The past cannot be changed. The future is yet in your power."
]

@app.context_processor
def inject_quote():
    return dict(quote=random.choice(inspirational_quotes))

@app.route('/')
def home():
    if 'user_id' in session:
        if session.get('role') == 'Counselor':
            return redirect(url_for('counselor_dashboard'))
        else:
            return redirect(url_for('dashboard'))
    return redirect(url_for('login_page'))

# Route for user login (GET request)
@app.route('/login', methods=['GET'])
def login_page():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

# Route for user login (POST request)
@app.route('/login', methods=['POST'])
def login_user():
    email = request.form['email']
    password = request.form['password']
    login_type = request.form['login_type']

    cur = mysql.connection.cursor()
    cur.execute("SELECT UserID, Password, UserName, Role FROM users WHERE Email = %s", [email])
    user = cur.fetchone()
    cur.close()

    if user and user[1] == password:
        # Check if the user's role matches the login type
        if login_type == 'counselor' and user[3] != 'Counselor':
            flash("This account is not registered as a counselor!", "danger")
            return redirect(url_for('login_page'))
        elif login_type == 'user' and user[3] == 'Counselor':
            flash("This account is registered as a counselor. Please select 'Counselor' login.", "danger")
            return redirect(url_for('login_page'))
        
        session['user_id'] = user[0]
        session['username'] = user[2]
        session['role'] = user[3]
        
        if user[3] == 'Counselor':
            flash(f"Welcome, Counselor {user[2]}! You have successfully logged in.", "success")
            return redirect(url_for('counselor_dashboard'))
        else:
            flash(f"Congratulations, {user[2]}! You have successfully logged in.", "success")
            return redirect(url_for('dashboard'))
    else:
        flash("Invalid email or password!", "danger")
        return redirect(url_for('login_page'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        phone = request.form['phone']
        gender = request.form['gender']
        age = request.form['age']
        
        # Get counselor-specific fields if registering as counselor
        qualifications = request.form.get('qualifications', '')
        specialization = request.form.get('specialization', '')

        cur = mysql.connection.cursor()
        
        # Validate counselor registration
        if role == 'Counselor':
            if not qualifications or not specialization:
                flash('Counselors must provide qualifications and specialization.', 'danger')
                return redirect(url_for('register'))
        
        # Find the max UserID and add 1, since it's not auto-incrementing
        cur.execute("SELECT MAX(UserID) FROM users")
        max_user_id = cur.fetchone()[0]
        new_user_id = max_user_id + 1 if max_user_id else 10001

        # Insert new user with the selected role and current date
        cur.execute("INSERT INTO users (UserID, UserName, Email, Password, Role, Created_At) VALUES (%s, %s, %s, %s, %s, %s)", 
                    (new_user_id, username, email, password, role, datetime.now().strftime('%Y-%m-%d')))
        
        # Create a corresponding profile using the new UserID
        cur.execute("INSERT INTO profiles (UserID, Phone, Gender, Age) VALUES (%s, %s, %s, %s)",
                    (new_user_id, phone, gender, age))
        
        # If registering as counselor, store additional information
        # For now, we'll store it in a comment field or create a simple text field
        # This can be extended later with a proper counselor_details table
        if role == 'Counselor':
            try:
                # Store counselor info in the counselor_details table
                cur.execute("INSERT INTO counselor_details (UserID, Qualifications, Specialization) VALUES (%s, %s, %s)",
                            (new_user_id, qualifications, specialization))
            except Exception as e:
                # If counselor_details table doesn't exist, just log the information
                counselor_info = f"Qualifications: {qualifications}, Specialization: {specialization}"
                print(f"New counselor registered: {username} - {counselor_info}")
                print(f"Note: counselor_details table doesn't exist. Please run add_counselor_details.sql")
        
        mysql.connection.commit()
        cur.close()
        
        role_message = "counselor" if role == "Counselor" else "user"
        flash(f'Registration successful as a {role_message}! Please log in.', 'success')
        return redirect(url_for('login_page'))

    return render_template('register.html')

@app.route('/appointments', methods=['GET', 'POST'])
def appointments():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    user_id = session['user_id']
    cur = mysql.connection.cursor()

    if request.method == 'POST':
        counselor_id = request.form['counselor_id']
        appointment_date = request.form['appointment_date']
        
        # Use the correct table name 'appointment'
        cur.execute("SELECT MAX(Appointment_ID) FROM appointment")
        max_id = cur.fetchone()[0]
        new_id = max_id + 1 if max_id else 30001
        
        # Use Counselor_ID and Appointment_ID from schema
        cur.execute("INSERT INTO appointment (Appointment_ID, UserID, Counselor_ID, S_ID, Appointment_Date, Status) VALUES (%s, %s, %s, 1, %s, 'Scheduled')",
                    (new_id, user_id, counselor_id, appointment_date))
        mysql.connection.commit()
        return redirect(url_for('appointments'))

    # Fetch user's appointments joining with users table for counselor name
    cur.execute("""
        SELECT a.Appointment_ID, a.Appointment_Date, a.Status, u.UserName as CounselorName
        FROM appointment a
        JOIN users u ON a.Counselor_ID = u.UserID
        WHERE a.UserID = %s
        ORDER BY a.Appointment_Date DESC
    """, [user_id])
    user_appointments_raw = cur.fetchall()

    # Get a list of appointment IDs for which feedback has been given
    cur.execute("SELECT Appointment_ID FROM session_feedback")
    feedback_given_ids = {row[0] for row in cur.fetchall()}

    # Combine data to pass to the template
    user_appointments = [
        (
            appt[0], appt[1], appt[2], appt[3],
            appt[0] in feedback_given_ids # Add a boolean for feedback status
        )
        for appt in user_appointments_raw
    ]

    # Fetch all counselors for the dropdown
    cur.execute("SELECT UserID, UserName FROM users WHERE Role = 'Counselor'")
    all_counselors = cur.fetchall()
    
    cur.close()

    return render_template('appointments.html', appointments=user_appointments, doctors=all_counselors, today=datetime.utcnow().date())

@app.route('/feedback/<int:appointment_id>', methods=['GET', 'POST'])
def leave_feedback(appointment_id):
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    cur = mysql.connection.cursor()
    
    # Verify this appointment belongs to the logged-in user and is in the past
    cur.execute("SELECT * FROM appointment WHERE Appointment_ID = %s AND UserID = %s", (appointment_id, session['user_id']))
    appointment = cur.fetchone()
    if not appointment or appointment[4] >= datetime.utcnow().date():
        flash("You can only leave feedback for past appointments.", "warning")
        return redirect(url_for('appointments'))

    # Check if feedback has already been submitted
    cur.execute("SELECT * FROM session_feedback WHERE Appointment_ID = %s", [appointment_id])
    if cur.fetchone():
        flash("You have already submitted feedback for this session.", "info")
        return redirect(url_for('appointments'))

    if request.method == 'POST':
        rating = request.form['rating']
        comment = request.form['comment']
        
        # Get counselor_id from the appointment
        counselor_id = appointment[2]  # Counselor_ID is at index 2
        
        cur.execute("INSERT INTO session_feedback (Appointment_ID, Rating, Comment) VALUES (%s, %s, %s)", 
                    (appointment_id, rating, comment))
        mysql.connection.commit()
        cur.close()
        
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('appointments'))

    cur.close()
    return render_template('feedback.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('dashboard.html')

@app.route('/counselor_dashboard')
def counselor_dashboard():
    if 'user_id' not in session or session.get('role') != 'Counselor':
        return redirect(url_for('login_page'))
    
    counselor_id = session['user_id']
    cur = mysql.connection.cursor()
    
    # Get counselor's own details
    try:
        cur.execute("""
            SELECT cd.Qualifications, cd.Specialization 
            FROM counselor_details cd 
            WHERE cd.UserID = %s
        """, [counselor_id])
        counselor_details = cur.fetchone()
    except Exception as e:
        # If counselor_details table doesn't exist, use default values
        counselor_details = ("Professional Counselor", "General Mental Health")
    
    # Get appointments for this counselor with user information
    cur.execute("""
        SELECT a.Appointment_ID, a.Appointment_Date, a.Status, u.UserName, u.UserID
        FROM appointment a
        JOIN users u ON a.UserID = u.UserID
        WHERE a.Counselor_ID = %s
        ORDER BY a.Appointment_Date DESC
    """, [counselor_id])
    appointments = cur.fetchall()
    
    cur.close()
    
    return render_template('counselor_dashboard.html', 
                         appointments=appointments, 
                         counselor_details=counselor_details)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT u.UserName, u.Email, p.Phone, p.Gender, p.Age, u.UserID
        FROM users u
        JOIN profiles p ON u.UserID = p.UserID
        WHERE u.UserID = %s
    """, [user_id])
    profile = cur.fetchone()
    cur.close()
    
    return render_template('profile.html', profile=profile)

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    
    user_id = session['user_id']
    username = request.form['username']
    phone = request.form['phone']
    gender = request.form['gender']
    age = request.form['age']
    
    cur = mysql.connection.cursor()
    cur.execute("UPDATE users SET UserName = %s WHERE UserID = %s", (username, user_id))
    cur.execute("UPDATE profiles SET Phone = %s, Gender = %s, Age = %s WHERE UserID = %s", (phone, gender, age, user_id))
    mysql.connection.commit()
    cur.close()
    
    session['username'] = username
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('profile'))

@app.route('/assessment', methods=['GET', 'POST'])
def assessment():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    
    questions = [
        {"id": "q1", "text": "In the past two weeks, how often have you felt nervous, anxious, or on edge?", "options": [
            ("Nearly every day", 1),
            ("More than half the days", 2),
            ("Several days", 3),
            ("Not at all", 4)
        ]},
        {"id": "q2", "text": "How often have you been bothered by feeling down, depressed, or hopeless?", "options": [
            ("Nearly every day", 1),
            ("Most days", 2),
            ("A few days", 3),
            ("Not at all", 4)
        ]},
        {"id": "q3", "text": "How often do you feel overwhelmed by your academic, career, or personal responsibilities?", "options": [
            ("Almost always", 1),
            ("Frequently", 2),
            ("Sometimes", 3),
            ("Rarely", 4)
        ]},
        {"id": "q4", "text": "How confident are you in your ability to manage unexpected problems or crises?", "options": [
            ("Not confident at all", 1),
            ("Not very confident", 2),
            ("Somewhat confident", 3),
            ("Very confident", 4)
        ]},
        {"id": "q5", "text": "Over the past month, how often have you felt that you were accomplishing things that are meaningful to you?", "options": [
            ("Never", 1),
            ("Rarely", 2),
            ("Occasionally", 3),
            ("Very often", 4)
        ]},
        {"id": "q6", "text": "How frequently do you experience physical symptoms like headaches, stomach aches, or trouble sleeping related to stress?", "options": [
            ("Constantly", 1),
            ("Frequently", 2),
            ("Occasionally", 3),
            ("Never", 4)
        ]},
        {"id": "q7", "text": "Do you find it easy to seek help when you are facing emotional or mental challenges?", "options": [
            ("Never", 1),
            ("Rarely", 2),
            ("Sometimes", 3),
            ("Always", 4)
        ]},
        {"id": "q8", "text": "How often do you feel confident about your future academic or career goals?", "options": [
            ("Never", 1),
            ("Sometimes", 2),
            ("Most of the time", 3),
            ("Always", 4)
        ]},
        {"id": "q9", "text": "In the last two weeks, how often have you felt disconnected from friends, family, or your support system?", "options": [
            ("Nearly every day", 1),
            ("Often", 2),
            ("A few days", 3),
            ("Not at all", 4)
        ]},
        {"id": "q10", "text": "How often have you been able to concentrate fully on what you are doing, whether studying, working, or relaxing?", "options": [
            ("Not at all", 1),
            ("A few days", 2),
            ("Most days", 3),
            ("Nearly every day", 4)
        ]}
    ]
    if request.method == 'POST':
        total_score = 0
        for q in questions:
            answer = request.form.get(q['id'])
            if answer is not None:
                total_score += int(answer)
        
        # Read comment patterns from database based on score ranges
        if total_score < 17:
            comment = "need care"
        elif total_score < 25:
            comment = "not okay"
        elif total_score < 35:
            comment = "okay"
        else:
            comment = "best"
            
        user_id = session['user_id']
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM assessment WHERE UserID = %s", [user_id])
        cur.execute("INSERT INTO assessment (UserID, Score, Comment) VALUES (%s, %s, %s)", (user_id, total_score, comment))
        # Crisis report logic
        today = datetime.now().date()
        if total_score < 17:
            # Only insert one crisis report per user per day
            cur.execute("SELECT COUNT(*) FROM crisis_report WHERE UserID = %s AND Report_Date = %s", (user_id, today))
            already_reported = cur.fetchone()[0]
            if not already_reported:
                cur.execute("SELECT MAX(Report_ID) FROM crisis_report")
                max_id = cur.fetchone()[0]
                new_id = max_id + 1 if max_id else 1001
                cur.execute("INSERT INTO crisis_report (Report_ID, UserID, Status, Report_Date) VALUES (%s, %s, %s, %s)", (new_id, user_id, comment, today))
                flash('A crisis report has been sent to your account. Please seek help or contact a counselor.', 'danger')
        else:
            flash('You are not in crisis. Good luck!', 'success')
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('assessment_results'))
    return render_template('assessment.html', questions=questions)

@app.route('/assessment_results')
def assessment_results():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    
    user_id = session['user_id']

    cur = mysql.connection.cursor()
    # Querying for only Score and Comment, as no date column exists.
    cur.execute("SELECT Score, Comment FROM assessment WHERE UserID = %s", [user_id])
    results = cur.fetchall()
    cur.close()

    return render_template('assessment_results.html', results=results)

@app.route('/assessment/delete', methods=['POST'])
def delete_assessment():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    
    # Use score and comment to identify the record to delete.
    score = request.form['score']
    comment = request.form['comment']
    
    cur = mysql.connection.cursor()
    # LIMIT 1 ensures only one record is deleted if there are duplicates.
    cur.execute("DELETE FROM assessment WHERE UserID = %s AND Score = %s AND Comment = %s LIMIT 1", 
                (session['user_id'], score, comment))
    mysql.connection.commit()
    cur.close()
    
    flash('Assessment record successfully deleted.', 'success')
    return redirect(url_for('assessment_results'))

@app.route('/change-password', methods=['GET', 'POST'])
def change_password():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    if request.method == 'POST':
        user_id = session['user_id']
        current_password = request.form['current_password']
        new_password = request.form['new_password']
        confirm_new_password = request.form['confirm_new_password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT Password FROM users WHERE UserID = %s", [user_id])
        user = cur.fetchone()

        if not user or user[0] != current_password:
            flash('Your current password is not correct.', 'danger')
            return redirect(url_for('change_password'))

        if new_password != confirm_new_password:
            flash('New passwords do not match.', 'danger')
            return redirect(url_for('change_password'))

        cur.execute("UPDATE users SET Password = %s WHERE UserID = %s", (new_password, user_id))
        mysql.connection.commit()
        cur.close()

        flash('Your password has been updated successfully.', 'success')
        return redirect(url_for('profile'))

    return render_template('change_password.html')

@app.route('/delete-account', methods=['POST'])
def delete_account():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    
    # Delete all related data manually due to partial ON DELETE CASCADE
    cur.execute("DELETE FROM session_feedback WHERE Appointment_ID IN (SELECT Appointment_ID FROM appointment WHERE UserID = %s)", [user_id])
    cur.execute("DELETE FROM appointment WHERE UserID = %s", [user_id])
    cur.execute("DELETE FROM crisis_report WHERE UserID = %s", [user_id])
    cur.execute("DELETE FROM assessment WHERE UserID = %s", [user_id])
    cur.execute("DELETE FROM services WHERE UserID = %s", [user_id])
    cur.execute("DELETE FROM resources WHERE UserID = %s", [user_id])
    
    # Delete counselor-specific data if user is a counselor
    try:
        cur.execute("DELETE FROM counselor_details WHERE UserID = %s", [user_id])
    except Exception as e:
        # Table might not exist, ignore the error
        pass
    
    cur.execute("DELETE FROM profiles WHERE UserID = %s", [user_id])
    cur.execute("DELETE FROM users WHERE UserID = %s", [user_id])
    mysql.connection.commit()
    cur.close()
    session.clear()
    flash('Your account and all related data have been permanently deleted.', 'success')
    return redirect(url_for('login_page'))

@app.route('/appointments/delete/<int:appointment_id>', methods=['POST'])
def delete_appointment(appointment_id):
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM appointment WHERE Appointment_ID = %s AND UserID = %s", (appointment_id, session['user_id']))
    mysql.connection.commit()
    cur.close()
    
    flash('Appointment successfully cancelled.', 'success')
    return redirect(url_for('appointments'))

@app.route('/counselors')
def counselors_page():
    cur = mysql.connection.cursor()
    try:
        # Try to join with counselor_details to get qualifications and specialization
        cur.execute("""
            SELECT u.UserID, u.UserName, cd.Qualifications, cd.Specialization 
            FROM users u 
            LEFT JOIN counselor_details cd ON u.UserID = cd.UserID 
            WHERE u.Role = 'Counselor'
        """)
        counselors_db = cur.fetchall()
    except Exception as e:
        # If counselor_details table doesn't exist, fall back to basic query
        cur.execute("SELECT UserID, UserName FROM users WHERE Role = 'Counselor'")
        counselors_db = cur.fetchall()
        # Add default values for qualifications and specialization
        counselors_db = [(c[0], c[1], "Professional Counselor", "General Mental Health") for c in counselors_db]
    
    cur.close()

    # Add random ratings between 4.0 and 4.9 for each counselor
    counselors_data = []
    for counselor in counselors_db:
        rating = round(random.uniform(4.0, 4.9), 1)
        # Handle cases where counselor_details might not exist yet
        qualifications = counselor[2] if len(counselor) > 2 and counselor[2] else "Professional Counselor"
        specialization = counselor[3] if len(counselor) > 3 and counselor[3] else "General Mental Health"
        counselors_data.append((counselor[0], counselor[1], f"{rating}/5.0", qualifications, specialization))

    return render_template('counselors.html', counselors=counselors_data)
    
@app.route('/resources')
def resources():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
        
    user_id = session['user_id']
    cur = mysql.connection.cursor()

    # Get the latest score for the current user
    cur.execute("SELECT Score FROM assessment WHERE UserID = %s", [user_id])
    score_result = cur.fetchone()

    s_id = None
    if score_result:
        score = score_result[0]
        # Determine the S_ID based on the score.
        if score <= 15: # Severe
            s_id = 4
        elif score <= 25: # Moderate
            s_id = 3
        elif score <= 35: # Mild
            s_id = 2
        else: # Minimal
            s_id = 1
    else:
        # Default for new users without an assessment
        s_id = 1

    # Fetch one correct resource link from the database using the S_ID.
    cur.execute("SELECT Link FROM resources WHERE S_ID = %s LIMIT 1", [s_id])
    resource_link = cur.fetchone()
    
    cur.close()

    # Only pass the single recommended link to the template.
    return render_template('resources.html', recommended_link=resource_link[0] if resource_link else None)

@app.route('/crisis_reports')
def crisis_reports():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    user_id = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("SELECT Report_Date, Status FROM crisis_report WHERE UserID = %s ORDER BY Report_Date DESC", [user_id])
    reports_raw = cur.fetchall()
    cur.close()

    reports = []
    for r in reports_raw:
        date_val = r[0]
        if isinstance(date_val, str):
            try:
                date_val = datetime.strptime(date_val, '%d-%b-%Y')
            except Exception:
                date_val = None
        reports.append((date_val, r[1]))

    return render_template('crisis_reports.html', reports=reports)

@app.route('/counselor_profile')
def counselor_profile():
    if 'user_id' not in session or session.get('role') != 'Counselor':
        return redirect(url_for('login_page'))
    
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    
    # Get basic profile information
    cur.execute("""
        SELECT u.UserName, u.Email, p.Phone, p.Gender, p.Age, u.UserID
        FROM users u
        JOIN profiles p ON u.UserID = p.UserID
        WHERE u.UserID = %s
    """, [user_id])
    profile = cur.fetchone()
    
    # Get counselor professional details
    try:
        cur.execute("""
            SELECT Qualifications, Specialization 
            FROM counselor_details 
            WHERE UserID = %s
        """, [user_id])
        counselor_details = cur.fetchone()
    except Exception as e:
        counselor_details = ("Professional Counselor", "General Mental Health")
    
    cur.close()
    
    return render_template('counselor_profile.html', profile=profile, counselor_details=counselor_details)

@app.route('/update_counselor_profile', methods=['POST'])
def update_counselor_profile():
    if 'user_id' not in session or session.get('role') != 'Counselor':
        return redirect(url_for('login_page'))
    
    user_id = session['user_id']
    username = request.form['username']
    phone = request.form['phone']
    gender = request.form['gender']
    age = request.form['age']
    qualifications = request.form['qualifications']
    specialization = request.form['specialization']
    
    cur = mysql.connection.cursor()
    
    # Update basic profile information
    cur.execute("UPDATE users SET UserName = %s WHERE UserID = %s", (username, user_id))
    cur.execute("UPDATE profiles SET Phone = %s, Gender = %s, Age = %s WHERE UserID = %s", (phone, gender, age, user_id))
    
    # Update counselor professional details
    try:
        cur.execute("""
            INSERT INTO counselor_details (UserID, Qualifications, Specialization) 
            VALUES (%s, %s, %s) 
            ON DUPLICATE KEY UPDATE 
            Qualifications = VALUES(Qualifications), 
            Specialization = VALUES(Specialization)
        """, (user_id, qualifications, specialization))
    except Exception as e:
        # If table doesn't exist, create it and insert
        cur.execute("""
            CREATE TABLE IF NOT EXISTS counselor_details (
                UserID INT(5) PRIMARY KEY,
                Qualifications VARCHAR(100) NOT NULL,
                Specialization VARCHAR(100) NOT NULL,
                FOREIGN KEY (UserID) REFERENCES users(UserID) ON DELETE CASCADE
            )
        """)
        cur.execute("INSERT INTO counselor_details (UserID, Qualifications, Specialization) VALUES (%s, %s, %s)",
                    (user_id, qualifications, specialization))
    
    mysql.connection.commit()
    cur.close()
    
    session['username'] = username
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('counselor_profile'))

if __name__ == '__main__':
    app.run(debug=True)
