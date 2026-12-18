-- Once, after Phase 4 clubs migration, on a backed-up database.
ALTER TABLE users ADD major VARCHAR(100) NOT NULL DEFAULT '',
 ADD photo MEDIUMBLOB, ADD photo_type VARCHAR(16);
CREATE TABLE subscriptions (
 student_id INT NOT NULL, club_id INT NOT NULL,
 PRIMARY KEY(student_id,club_id),
 FOREIGN KEY(student_id) REFERENCES users(id) ON DELETE CASCADE,
 FOREIGN KEY(club_id) REFERENCES clubs(id) ON DELETE CASCADE
);
