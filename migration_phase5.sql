USE campus_hub;

-- FR13: Add budget column to events
ALTER TABLE events
ADD COLUMN budget DECIMAL(10, 2) DEFAULT 0.00;

-- FR14 + Bonus Expense Categories
CREATE TABLE IF NOT EXISTS expenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    category ENUM('Venue', 'Catering', 'Marketing', 'Equipment', 'Other') DEFAULT 'Other',
    description VARCHAR(255),
    created_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE
);
