CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'student',
    major VARCHAR(100) DEFAULT '',
    photo MEDIUMBLOB,
    photo_type VARCHAR(16)
);

CREATE TABLE clubs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    created_by INT,
    status VARCHAR(20) DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(id)
);

CREATE TABLE events (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    club_id INT,
    created_by INT,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    start_date DATETIME,
    location VARCHAR(200),
    capacity INT,
    status VARCHAR(20) DEFAULT 'Pending',
    club_category VARCHAR(100),
    FOREIGN KEY (club_id) REFERENCES clubs(id),
    FOREIGN KEY (created_by) REFERENCES users(id)
);

CREATE TABLE registrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    event_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'Active',
    UNIQUE (student_id, event_id),
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (event_id) REFERENCES events(event_id)
);

CREATE TABLE subscriptions (
    student_id INT NOT NULL,
    club_id INT NOT NULL,
    PRIMARY KEY (student_id, club_id),
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (club_id) REFERENCES clubs(id)
);

CREATE TABLE event_feedback (
    student_id INT NOT NULL,
    event_id INT NOT NULL,
    rating INT NOT NULL,
    review VARCHAR(500),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, event_id),
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (event_id) REFERENCES events(event_id),
    CHECK (rating BETWEEN 1 AND 5)
);

-- FR13: Add budget column to events
ALTER TABLE events
ADD COLUMN budget DECIMAL(10, 2) DEFAULT 0.00;

-- FR14 + Bonus Expense Categories
CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT,
    club_id INT NOT NULL,
    expense_date DATE NOT NULL,
    FOREIGN KEY (club_id) REFERENCES clubs(id),
    amount DECIMAL(10, 2) NOT NULL,
    category ENUM('Venue', 'Catering', 'Marketing', 'Equipment', 'Other') DEFAULT 'Other',
    description VARCHAR(255),
    created_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE
);

ALTER TABLE clubs ADD Logo VARCHAR(500);
CREATE VIEW Club AS SELECT id AS ClubID, name AS Name, description AS Description, Logo FROM clubs;
CREATE VIEW Event AS SELECT event_id AS EventID,title AS Title,DATE(start_date) AS Date,TIME(start_date) AS Time,location AS Location,capacity AS Capacity,description AS Description,status AS ApprovalStatus FROM events;
CREATE TABLE Budget (BudgetID INT PRIMARY KEY AUTO_INCREMENT, ClubID INT NOT NULL UNIQUE, AllocatedAmount DECIMAL(12,2) NOT NULL, RemainingAmount DECIMAL(12,2) NOT NULL, FOREIGN KEY (ClubID) REFERENCES clubs(id));
CREATE VIEW Expense AS SELECT id AS ExpenseID,club_id AS ClubID,amount AS Amount,expense_date AS Date,description AS Description FROM expenses;
ALTER TABLE users ADD notice_mode ENUM('all','registered','clubs') NOT NULL DEFAULT 'all';


CREATE TABLE IF NOT EXISTS event_favorites (
    student_id INT NOT NULL,
    event_id INT NOT NULL,
    PRIMARY KEY (student_id, event_id),
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (event_id) REFERENCES events(event_id)
);

ALTER TABLE clubs ADD manager_id INT, ADD logo_image MEDIUMBLOB, ADD FOREIGN KEY (manager_id) REFERENCES users(id);
ALTER TABLE registrations ADD ticket CHAR(48) CHARACTER SET ascii COLLATE ascii_bin UNIQUE, ADD checked_in DATETIME;

CREATE TABLE waiting_list (
    id INT PRIMARY KEY AUTO_INCREMENT,student_id INT NOT NULL,event_id INT NOT NULL,
    UNIQUE(student_id,event_id),FOREIGN KEY(student_id) REFERENCES users(id),
    FOREIGN KEY(event_id) REFERENCES events(event_id));
