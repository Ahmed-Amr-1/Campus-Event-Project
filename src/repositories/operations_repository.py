from models.modelsuser import get_connection


def query(sql, params=(), write=False):
    db = get_connection()
    try:
        with db.cursor(dictionary=True) as cursor:
            cursor.execute(sql, params)
            if write:
                db.commit()
                return cursor.rowcount
            return cursor.fetchall()
    finally:
        db.close()


def assign_manager(club, email, logo):
    db = get_connection()
    try:
        with db.cursor() as cursor:
            cursor.execute("SELECT id FROM clubs WHERE id=%s FOR UPDATE", (club,))
            if not cursor.fetchone():
                return False
            cursor.execute("SELECT id FROM users WHERE email=%s AND role IN ('student','manager','club_manager') FOR UPDATE", (email,))
            user = cursor.fetchone()
            if not user:
                return False
            uid = user[0]
            cursor.execute("UPDATE users SET role='manager' WHERE id=%s", (uid,))
            cursor.execute("UPDATE clubs SET manager_id=%s, logo_image=COALESCE(%s,logo_image) WHERE id=%s", (uid, logo, club))
            cursor.execute("UPDATE events SET created_by=%s WHERE club_id=%s AND status IN ('Pending','Approved')", (uid,club))
            db.commit()
            return True
    finally:
        db.close()


def logo(club):
    rows = query("SELECT logo_image FROM clubs WHERE id=%s", (club,))
    return rows[0]["logo_image"] if rows else None


def ticket(student, event):
    rows = query("SELECT r.ticket FROM registrations r JOIN events e ON e.event_id=r.event_id "
                 "WHERE r.student_id=%s AND r.event_id=%s AND r.status='Active' AND e.status='Approved'",
                 (student,event))
    return rows[0]["ticket"] if rows else None


def check_in(event, ticket_code):
    return query("UPDATE registrations r JOIN events e ON e.event_id=r.event_id "
                 "SET r.status='Attended', r.checked_in=NOW() "
                 "WHERE r.event_id=%s AND r.status='Active' AND e.status='Approved' "
                 "AND r.ticket=%s", (event,ticket_code), True)==1


def complete(event):
    return query("UPDATE events SET status='Completed' WHERE event_id=%s AND status='Approved' AND start_date<=NOW()",
                 (event,), True)==1


def event_club(event):
    rows = query("SELECT club_id FROM events WHERE event_id=%s", (event,))
    return rows[0]["club_id"] if rows else None


def report(kind, manager):
    if kind == "attendance":
        sql = ("SELECT c.name AS club,e.title AS event,u.name AS student,u.email,r.status,r.checked_in "
               "FROM registrations r JOIN users u ON u.id=r.student_id JOIN events e ON e.event_id=r.event_id "
               "JOIN clubs c ON c.id=e.club_id")
    else:
        sql = ("SELECT c.name AS club,x.expense_date,x.description,x.amount,x.category "
               "FROM expenses x JOIN clubs c ON c.id=x.club_id")
    if manager is None:
        return query(sql)
    return query(sql+" WHERE COALESCE(c.manager_id,c.created_by)=%s AND c.status='approved'",(manager,))


def tickets(uid):
    return query("SELECT e.event_id,e.title,e.start_date FROM registrations r JOIN events e ON r.event_id=e.event_id "
                 "WHERE r.student_id=%s AND r.status='Active' AND e.status='Approved' ORDER BY e.start_date",(uid,))
