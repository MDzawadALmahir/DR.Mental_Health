#!/usr/bin/env python3
"""
Script to set up the counselor_details table in the mentalHealth database.
Run this script to create the table and add sample data for existing counselors.
"""

from flask import Flask
from flask_mysqldb import MySQL
import os

# Create a minimal Flask app for database operations
app = Flask(__name__)
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'mentalHealth'

mysql = MySQL(app)

def setup_counselor_table():
    try:
        with app.app_context():
            cur = mysql.connection.cursor()
            
            # Create the counselor_details table
            create_table_query = """
            CREATE TABLE IF NOT EXISTS counselor_details (
                UserID INT(5) PRIMARY KEY,
                Qualifications VARCHAR(100) NOT NULL,
                Specialization VARCHAR(100) NOT NULL,
                FOREIGN KEY (UserID) REFERENCES users(UserID) ON DELETE CASCADE
            )
            """
            
            cur.execute(create_table_query)
            print("✓ counselor_details table created successfully!")
            
            # Add sample data for existing counselors
            insert_data_query = """
            INSERT INTO counselor_details (UserID, Qualifications, Specialization) VALUES
            (10016, 'PhD in Clinical Psychology, Licensed Therapist', 'Anxiety, Depression, Trauma'),
            (10028, 'Master of Social Work, Licensed Clinical Social Worker', 'Family Therapy, Grief Counseling'),
            (10036, 'PhD in Counseling Psychology, Certified Mental Health Counselor', 'Stress Management, Personal Growth'),
            (10042, 'Master of Psychology, Licensed Professional Counselor', 'Cognitive Behavioral Therapy, Addiction'),
            (10054, 'PhD in Clinical Psychology, Licensed Psychologist', 'Depression, Anxiety, Relationship Issues')
            ON DUPLICATE KEY UPDATE 
            Qualifications = VALUES(Qualifications),
            Specialization = VALUES(Specialization)
            """
            
            cur.execute(insert_data_query)
            mysql.connection.commit()
            print("✓ Sample counselor data added successfully!")
            
            # Verify the table was created
            cur.execute("SELECT COUNT(*) FROM counselor_details")
            count = cur.fetchone()[0]
            print(f"✓ Total counselors in database: {count}")
            
            cur.close()
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        print("✓ Setup complete!")

if __name__ == "__main__":
    print("Setting up counselor_details table...")
    setup_counselor_table()
    print("\nYou can now run your Flask application.") 