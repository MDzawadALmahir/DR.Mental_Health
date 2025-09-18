-- Add counselor_details table to existing mentalHealth database
USE mentalHealth;

CREATE TABLE IF NOT EXISTS counselor_details (
    UserID INT(5) PRIMARY KEY,
    Qualifications VARCHAR(100) NOT NULL,
    Specialization VARCHAR(100) NOT NULL,
    FOREIGN KEY (UserID) REFERENCES users(UserID) ON DELETE CASCADE
);

-- Add some sample data for existing counselors
INSERT INTO counselor_details (UserID, Qualifications, Specialization) VALUES
(10016, 'PhD in Clinical Psychology, Licensed Therapist', 'Anxiety, Depression, Trauma'),
(10028, 'Master of Social Work, Licensed Clinical Social Worker', 'Family Therapy, Grief Counseling'),
(10036, 'PhD in Counseling Psychology, Certified Mental Health Counselor', 'Stress Management, Personal Growth'),
(10042, 'Master of Psychology, Licensed Professional Counselor', 'Cognitive Behavioral Therapy, Addiction'),
(10054, 'PhD in Clinical Psychology, Licensed Psychologist', 'Depression, Anxiety, Relationship Issues');

COMMIT; 