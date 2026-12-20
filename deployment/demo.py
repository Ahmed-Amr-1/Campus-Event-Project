from pathlib import Path
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import webbrowser
import mysql.connector
from werkzeug.security import generate_password_hash

base = Path(__file__).resolve().parents[1]
exe = shutil.which("mysqld") or r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe"
if not Path(exe).is_file():
    raise SystemExit("Install MySQL Server 8.0 or use Docker Compose.")


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def launch(root):
    data = root / "mysql"
    password = secrets.token_hex(20)
    root_key = secrets.token_hex(20)
    demo_key = secrets.token_hex(6)
    mysql_port = port()
    init = root / "bootstrap.sql"
    init.write_text(f"""ALTER USER 'root'@'localhost' IDENTIFIED BY '{root_key}';
CREATE DATABASE campus_demo;
CREATE USER 'campus_app'@'localhost' IDENTIFIED BY '{password}';
GRANT SELECT,INSERT,UPDATE,DELETE ON campus_demo.* TO 'campus_app'@'localhost';
SELECT 1 INTO OUTFILE '{(root/"ready").as_posix()}';
""")
    args = [str(exe),"--no-defaults","--datadir="+str(data),"--console"]
    subprocess.run(args+["--initialize-insecure"],check=True,stderr=subprocess.DEVNULL)
    server = subprocess.Popen(args+["--bind-address=127.0.0.1","--port="+str(mysql_port),
        "--mysqlx=OFF","--secure-file-priv="+str(root),"--init-file="+str(init)],stderr=subprocess.DEVNULL)
    db = None
    try:
        for _ in range(160):
            if server.poll() is not None:
                raise RuntimeError("Temporary MySQL failed to start.")
            if (root/"ready").exists():
                try:
                    db=mysql.connector.connect(host="127.0.0.1",port=mysql_port,user="root",
                                               password=root_key,database="campus_demo",connection_timeout=3)
                    break
                except mysql.connector.Error:
                    pass
            time.sleep(.2)
        if not db:
            raise RuntimeError("MySQL timeout")
        cur=db.cursor()
        cur.execute("SELECT @@datadir")
        if Path(cur.fetchone()[0]).resolve()!=data.resolve():
            raise RuntimeError("Unexpected server")
        for name in ["schema","seed"]:
            for statement in (base/"deployment"/(name+".sql")).read_text().split(";"):
                if statement.strip():
                    cur.execute(statement)
        for role in ["student","manager","admin"]:
            cur.execute("INSERT INTO users(name,email,password_hash,role) VALUES(%s,%s,%s,%s)",
                        (role.title(),role+"@zewailcity.edu.eg",generate_password_hash(demo_key),role))
        cur.execute("INSERT INTO clubs(name,description,status,created_by,manager_id) VALUES('Science','Science Club','approved',2,2)")
        cur.execute("UPDATE events SET club_id=1,created_by=2,budget=500")
        cur.execute("INSERT INTO Budget(ClubID,AllocatedAmount,RemainingAmount) VALUES(1,1000,1000)")
        cur.execute("INSERT INTO events(title,description,status,club_id,created_by,capacity,location,start_date) VALUES('Lab check-in','Practice attendance','Approved',1,2,15,'Lab',NOW()-INTERVAL 1 HOUR)")
        cur.execute("INSERT INTO registrations(student_id,event_id,status,ticket) VALUES(1,2,'Active',%s)",(secrets.token_hex(24),))
        db.commit()
        os.environ.update(CAMPUS_DB_NAME="campus_demo",CAMPUS_DB_PASSWORD=password,
            CAMPUS_DB_HOST="127.0.0.1",CAMPUS_DB_PORT=str(mysql_port),CAMPUS_SESSION_SECRET=secrets.token_hex(32))
        for k in list(os.environ):
            if k.startswith("CAMPUS_MAIL_"):
                del os.environ[k]
        sys.path.insert(0,str(base/"src"))
        import app
        site=app.create_app() if hasattr(app,"create_app") else app.app
        site.debug=False
        if "--check" in sys.argv:
            for role in ("student","manager","admin"):
                client=site.test_client()
                client.get("/login")
                with client.session_transaction() as state:
                    token=state["form_token"]
                response=client.post("/login",data=dict(email=role+"@zewailcity.edu.eg",password=demo_key,form_token=token),follow_redirects=True)
                assert response.status_code==200 and b"Edit profile" in response.data
                if role=="student":
                    assert client.get("/events/2/ticket.png").mimetype=="image/png"
                if role=="manager":
                    assert client.get("/events/2/check-in").status_code==200
                if role=="admin":
                    assert client.get("/clubs").status_code==200
            print("Demo accounts and routes OK")
            return
        from werkzeug.serving import make_server
        http=make_server("127.0.0.1",0,site,threaded=True)
        url="http://127.0.0.1:"+str(http.server_port)
        print("\nLocal demo only. Closing this demo discards changes.\n"+url)
        for role in ("student","manager","admin"):
            print(role+"@zewailcity.edu.eg")
        print("Temporary password for all three accounts:",demo_key)
        webbrowser.open(url)
        http.serve_forever()
    finally:
        if db:
            db.close()
        if server.poll() is None:
            server.terminate()
        server.wait(timeout=20)


if __name__=="__main__":
    print("Starting an isolated demo...")
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            launch(Path(tmp))
    except KeyboardInterrupt:
        print("Demo stopped.")
