import os
from pathlib import Path
from datetime import datetime, timedelta
import pytest
from models.modelsuser import get_connection

pytestmark = pytest.mark.skipif(os.getenv("CAMPUS_INTEGRATION") != "1",
                                reason="needs a fresh campus_hub_test database")


def test_campus_workflows(monkeypatch):
    import app as module
    monkeypatch.setenv("CAMPUS_DB_NAME", "campus_hub_test")
    bonus = hasattr(module, "create_app")
    app = module.create_app("testing") if bonus else module.app
    monkeypatch.setitem(app.config, "TESTING", True)
    monkeypatch.delitem(app.config, "TEST_USERS", raising=False)
    with app.app_context():
        db = get_connection()
        try:
            cursor = db.cursor()
            cursor.execute("SELECT DATABASE()")
            assert cursor.fetchone()[0] == "campus_hub_test"
            cursor.execute("SHOW TABLES")
            assert not cursor.fetchall(), "Use a fresh empty test database"
            for name in ("schema","seed"):
                sql = (Path(__file__).parents[1]/"deployment"/(name+".sql")).read_text()
                for statement in sql.split(";"):
                    if statement.strip():
                        cursor.execute(statement)
            db.autocommit = True
            def value(sql):
                cursor.execute(sql)
                return cursor.fetchone()[0]
            def user(role):
                c = app.test_client()
                c.get("/register")
                with c.session_transaction() as s:
                    token = s["form_token"]
                fields = dict(name=role,email=role+"@zewailcity.edu.eg",password="Sample-pass9",form_token=token)
                assert c.post("/register",data=fields).status_code == 302
                cursor.execute("UPDATE users SET role=%s WHERE email=%s",(role,fields["email"]))
                assert c.post("/login",data=fields).status_code == 302
                assert c.get("/profile").status_code == 200
                return c
            admin = user("admin")
            manager = user("manager")
            student = user("student")
            def pages(client, *paths):
                for path in paths:
                    assert client.get(path).status_code == 200,path
            def post(client,path,**fields):
                with client.session_transaction() as s:
                    fields.update(page_key=s.get("page_key",""),token=s.get("event_token",""),form_token=s.get("form_token",""))
                response=client.post(path,data=fields)
                assert response.status_code in (200,302),(path,response.status_code)
            pages(student,"/","/profile/edit")
            assert student.post("/register/2").status_code == 400
            assert student.get("/budgets").status_code == 403
            assert student.post("/events/approve/1").status_code == 403
            pages(manager,"/clubs/create")
            post(manager,"/clubs/create",name="Science",description="Science society",category="Science")
            assert value("SELECT COUNT(*) FROM clubs")==1
            pages(admin,"/admin/approvals")
            post(admin,"/admin/club/1/approved")
            assert b"Not allocated" in admin.get("/budgets").data
            assert b"Allocate Budget" in admin.get("/profile").data
            assert b"Admin Panel" not in manager.get("/events/create").data
            pages(manager,"/events/create")
            future = datetime.now()+timedelta(days=5)
            for title in ("Lab","Talk","Meet"):
                post(manager,"/events/create",title=title,description="Club session",club_id=1,
                     event_date=future.date().isoformat(),event_time="16:00",location="Hall",capacity=10)
            assert value("SELECT COUNT(*) FROM events")==4
            pages(admin,"/admin/approvals","/events/pending")
            post(admin,"/admin/event/2/approved")
            post(admin,"/events/approve/3")
            post(admin,"/events/reject/4")
            assert value("SELECT status FROM events WHERE event_id=4")=="Rejected"
            pages(manager,"/manage-events","/events/2/edit")
            post(manager,"/events/2/edit",title="New Lab",description="Science",location="Lab",
                 start_date=future.isoformat(timespec="minutes"),capacity=15)
            assert value("SELECT title FROM events WHERE event_id=2")=="New Lab"
            post(manager,"/events/3/cancel")
            assert value("SELECT status FROM events WHERE event_id=3")=="Cancelled"
            pages(student,"/events?keyword=Lab&club_category=Science&date_from=2020-01-01&date_to=2099-01-01","/calendar","/events/2")
            from time import perf_counter
            assert b"Only students can register" in manager.get("/events/2").data
            assert b"<button>Register</button>" in student.get("/events/2").data
            start_registration=perf_counter()
            post(student,"/register/2")
            assert b"Seats available: 14 / 15" in student.get("/events/2").data
            pages(student, "/events/2")
            assert student.get("/events/2/ticket.png").mimetype=="image/png"
            print("Registration through QR seconds",round(perf_counter()-start_registration,3))
            pages(student,"/events/2","/my-tickets")
            old = student.get("/events/2/ticket.png")
            assert old.status_code == 200
            assert manager.get("/events/2/ticket.png").status_code == 404
            post(student,"/register/2")
            post(student,"/cancel/2")
            assert value("SELECT status FROM registrations WHERE event_id=2")=="Cancelled"
            post(student,"/register/2")
            assert value("SELECT status FROM registrations WHERE event_id=2")=="Active"
            post(student,"/clubs/1/subscription",action="follow")
            assert b"New Lab" in student.get("/profile").data
            if bonus:
                post(student,"/favorites/2/add")
                assert b"Saved to Favorites" in student.get("/events").data
                assert b"Saved to Favorites" in student.get("/events/2").data
                assert b"New Lab" in student.get("/favorites").data
                post(student,"/favorites/2/remove")
                assert value("SELECT COUNT(*) FROM event_favorites")==0
                post(student,"/preferences",mode="clubs")
            post(admin,"/budgets/allocate",club_id=1,amount=100)
            assert b"Budget allocated successfully" in admin.get("/budgets").data
            assert b"Budget allocated successfully" not in admin.get("/admin/approvals").data
            assert b"Allocate New Budget" not in manager.get("/budgets").data
            pages(manager,"/budgets","/expenses/add","/expenses")
            assert manager.post("/expenses/add",data={"club_id":77}).status_code==403
            post(admin,"/admin/event/2/budget",budget=100)
            post(manager,"/events/2/budget",amount=85,description="Hall",category="Venue")
            assert manager.get("/events/2/budget").data.count(b"WARNING:")==1
            pages(admin,"/events/2/budget")
            assert value("SELECT SUM(amount) FROM expenses")==85
            pages(admin,"/clubs","/clubs/add","/budgets/allocate","/expenses/add")
            post(admin,"/clubs/add",name="Music",description="Club",logo="logo")
            assert b"Arts &amp; Culture" in student.get("/events").data
            assert b"Academic" in student.get("/events").data
            assert b"New Lab" in student.get("/events?club_category=Science").data
            assert b"New Lab" not in student.get("/events?club_category=Academic").data
            assert value("SELECT category FROM clubs WHERE id=2")=="General"
            post(admin,"/clubs/add",name="Music",description="Duplicate")
            assert value("SELECT COUNT(*) FROM clubs")==2
            pages(admin,"/clubs/edit/2")
            post(admin,"/clubs/edit/2",name="Choir",description="Music",logo="logo")
            assert value("SELECT name FROM clubs WHERE id=2")=="Choir"
            post(admin,"/clubs/delete/2")
            assert value("SELECT COUNT(*) FROM clubs")==1
            post(admin,"/budgets/allocate",club_id=1,amount=100)
            post(manager,"/expenses/add",club_id=1,amount=1000,date="2026-12-01",description="Too much")
            post(manager,"/expenses/add",club_id=1,amount=100,date="2026-12-01",description="Transport")
            assert value("SELECT RemainingAmount FROM Budget WHERE ClubID=1")==15
            assert value("SELECT COUNT(*) FROM expenses")==2
            pages(admin,"/expenses","/budgets","/reports")
            post(admin,"/clubs/delete/1")
            assert value("SELECT COUNT(*) FROM clubs")==1
            from io import BytesIO
            from PIL import Image
            from time import perf_counter
            setup = "/clubs/1/setup"
            pages(admin,setup)
            with admin.session_transaction() as state:
                form = state["ops_token"]
            logo = BytesIO()
            Image.new("RGB",(20,20),"blue").save(logo,format="PNG")
            logo.seek(0)
            data = dict(ops_token=form,email="manager@zewailcity.edu.eg",logo=(logo,"club.png"))
            assert admin.post(setup,data=data).status_code==302
            assert student.get("/clubs/1/logo").mimetype=="image/png"
            assert student.get(setup).status_code==403
            assert value("SELECT manager_id FROM clubs WHERE id=1")==2
            start=perf_counter()
            pages(student,"/events")
            print("Dashboard seconds",round(perf_counter()-start,3))
            start=perf_counter()
            ticket=student.get("/events/2/ticket.png")
            print("QR endpoint seconds",round(perf_counter()-start,3))
            assert ticket.mimetype=="image/png" and ticket.data!=old.data
            path="/events/2/check-in"
            assert student.get(path).status_code==403
            outsider=user("club_manager")
            assert outsider.get(path).status_code==403
            assert b"New Lab" not in outsider.get("/reports/attendance.csv").data
            pages(manager,path,"/reports/download")
            with manager.session_transaction() as state:
                token=state["ops_token"]
            def scan(picture):
                return manager.post(path,data=dict(ops_token=token,ticket=(BytesIO(picture),"ticket.png")))
            assert scan(old.data).status_code==409
            assert scan(b"invalid").status_code==400
            assert scan(ticket.data).status_code==200
            assert scan(ticket.data).status_code==409
            assert value("SELECT status FROM registrations WHERE event_id=2")=="Attended"
            assert b"Attended" in manager.get("/reports/attendance.csv").data
            assert b"Transport" in admin.get("/reports/expenses.csv").data
            assert student.get("/reports/expenses.csv").status_code==403
            finish=dict(ops_token=token,finish=1)
            assert manager.post(path,data=finish).status_code==409
            cursor.execute("UPDATE events SET start_date=NOW()-INTERVAL 1 DAY WHERE event_id=2")
            assert manager.post(path,data=finish).status_code==302
            cursor.execute("UPDATE events SET capacity=1 WHERE event_id=1")
            other=user("guest")
            cursor.execute("UPDATE users SET role='student' WHERE role='guest'")
            post(student,"/register/1")
            post(other,"/register/1",wait="yes")
            other.get("/events/1")
            waiting = other.get("/events/1").data
            assert b"on the waiting list" in waiting
            assert b"<button>Register</button>" not in waiting
            post(other,"/register/1",wait="yes")
            assert value("SELECT COUNT(*) FROM waiting_list")==1
            post(student,"/cancel/1")
            assert value("SELECT COUNT(*) FROM waiting_list")==0
            assert other.get("/events/1/ticket.png").status_code==200
            closed = student.get("/events/2").data
            assert b"Registration is closed" in closed
            assert b"ticket.png" not in closed
            assert b"<button>Register</button>" not in closed
            pages(student,"/feedback")
            post(student,"/feedback",event_id=2,rating=5,review="Useful")
            assert value("SELECT rating FROM event_feedback")==5
            assert b"Your feedback was saved" in student.get("/feedback").data
        finally:
            db.close()
