from models.modelsuser import get_connection
from repositories.user_repository import UserRepository


class AccountRepository(UserRepository):
    def query(self, sql, args, write=False):
        connection = get_connection()
        try:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(sql, args)
                if write:
                    connection.commit()
                    return cursor.rowcount
                return cursor.fetchall()
        finally:
            connection.close()

    def profile(self, uid):
        rows = self.query("SELECT id,name,email,role,major,notice_mode,photo IS NOT NULL AS has_photo FROM users WHERE id=%s", (uid,))
        return rows[0] if rows else None

    def photo(self, uid):
        return self.query("SELECT photo,photo_type FROM users WHERE id=%s", (uid,))[0]

    def edit(self, uid, name, major, photo, mime):
        self.query("""UPDATE users SET name=%s,major=%s,photo=COALESCE(%s,photo),
                   photo_type=COALESCE(%s,photo_type) WHERE id=%s""", (name,major,photo,mime,uid), True)

    def clubs(self, uid):
        return self.query("""SELECT c.id,c.name,s.student_id IS NOT NULL AS following
            FROM clubs c LEFT JOIN subscriptions s ON c.id=s.club_id AND s.student_id=%s
            WHERE c.status='approved' ORDER BY c.name""", (uid,))

    def follow(self, uid, cid, enabled):
        if enabled:
            self.query("""INSERT INTO subscriptions(student_id,club_id) VALUES(%s,%s)
                ON DUPLICATE KEY UPDATE club_id=VALUES(club_id)""", (uid,cid), True)
        else:
            self.query("DELETE FROM subscriptions WHERE student_id=%s AND club_id=%s", (uid,cid), True)

    def set_mode(self, uid, mode):
        self.query("UPDATE users SET notice_mode=%s WHERE id=%s", (mode,uid), True)

    def updates(self, uid):
        return self.query("""SELECT DISTINCT e.event_id,e.title,e.start_date,e.status,
            r.student_id IS NOT NULL AS registered,s.student_id IS NOT NULL AS following
            FROM events e LEFT JOIN registrations r ON r.event_id=e.event_id
            AND r.student_id=%s AND r.status='Active'
            LEFT JOIN subscriptions s ON e.club_id=s.club_id AND s.student_id=%s
            WHERE r.student_id IS NOT NULL OR s.student_id IS NOT NULL ORDER BY e.start_date""",(uid,uid))

    def replace_password(self, uid, old_hash, new_hash):
        return self.query("UPDATE users SET password_hash=%s WHERE id=%s AND password_hash=%s",
                          (new_hash,uid,old_hash), True) == 1
