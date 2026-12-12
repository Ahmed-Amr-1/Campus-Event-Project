USE campus_hub;

INSERT INTO events
(title, description, capacity, status, start_date, location, club_category)
VALUES
(
    'AI Workshop',
    'Introduction to Artificial Intelligence',
    50,
    'Approved',
    DATE_ADD(NOW(), INTERVAL 7 DAY),
    'Zewail City Campus',
    'Technology'
),
(
    'Football Tournament',
    'Campus football competition',
    30,
    'Approved',
    DATE_ADD(NOW(), INTERVAL 14 DAY),
    'Sports Field',
    'Sports'
),
(
    'Art Exhibition',
    'Student artwork exhibition',
    40,
    'Approved',
    DATE_ADD(NOW(), INTERVAL 21 DAY),
    'Main Hall',
    'Arts'
);