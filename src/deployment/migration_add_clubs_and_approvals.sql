-- Migration for the EXISTING campus_hub database.
-- Back up your database before running. Run only ONCE, after the original schema exists.
-- Do NOT import New folder/schema.sql: that is an incompatible separate database.
USE campus_hub;

CREATE TABLE IF NOT EXISTS clubs (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    category VARCHAR(50),
    created_by INT NOT NULL,
    status ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_clubs_created_by FOREIGN KEY (created_by) REFERENCES users(id)
) ENGINE=InnoDB;

ALTER TABLE events
    ADD COLUMN club_id INT NULL,
    ADD COLUMN created_by INT NULL,
    ADD COLUMN created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ADD CONSTRAINT fk_events_club FOREIGN KEY (club_id) REFERENCES clubs(id),
    ADD CONSTRAINT fk_events_created_by FOREIGN KEY (created_by) REFERENCES users(id);

-- After an actual user has REGISTERED through the app, grant one trusted account the admin role:
-- UPDATE users SET role = 'admin' WHERE email = 'YOUR_REAL_REGISTERED_ADMIN_EMAIL';
-- Never set a default account to admin or trust the role passed by the browser.
