import sqlite3
from pathlib import Path
from datetime import datetime

def get_connection(db_path="data/dairy.db"):
    Path(db_path).parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(db_path)
    conn.row_factory=sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db(db_path="data/dairy.db"):
    with get_connection(db_path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS farmers(id INTEGER PRIMARY KEY AUTOINCREMENT,farmer_code TEXT UNIQUE,name TEXT NOT NULL,phone TEXT,village TEXT,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS collections(id INTEGER PRIMARY KEY AUTOINCREMENT,farmer_id INTEGER NOT NULL REFERENCES farmers(id),collection_date TEXT NOT NULL,quantity_litres REAL NOT NULL CHECK(quantity_litres>0),shift TEXT NOT NULL,fat_percent REAL,snf_percent REAL,notes TEXT,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS quality_tests(id INTEGER PRIMARY KEY AUTOINCREMENT,collection_id INTEGER NOT NULL REFERENCES collections(id),sample_id TEXT NOT NULL,test_name TEXT NOT NULL,result_value TEXT NOT NULL,instrument TEXT,operator TEXT,workflow_status TEXT NOT NULL,notes TEXT,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS batches(id INTEGER PRIMARY KEY AUTOINCREMENT,batch_code TEXT NOT NULL UNIQUE,batch_date TEXT NOT NULL,quantity_litres REAL NOT NULL CHECK(quantity_litres>0),status TEXT NOT NULL,destination TEXT,notes TEXT,created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT,farmer_id INTEGER NOT NULL REFERENCES farmers(id),period_start TEXT NOT NULL,period_end TEXT NOT NULL,total_litres REAL NOT NULL,rate_per_litre REAL NOT NULL,adjustment REAL NOT NULL DEFAULT 0,amount REAL NOT NULL,created_at TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_collections_date ON collections(collection_date);
        CREATE INDEX IF NOT EXISTS idx_collections_farmer ON collections(farmer_id);
        CREATE INDEX IF NOT EXISTS idx_quality_collection ON quality_tests(collection_id);
        """)
    return db_path

def _now(): return datetime.now().astimezone().isoformat(timespec="seconds")

def add_farmer(db_path,name,phone="",village="",farmer_code=""):
    if not name.strip(): raise ValueError("Farmer name is required.")
    with get_connection(db_path) as conn:
        try:
            cur=conn.execute("INSERT INTO farmers(farmer_code,name,phone,village,created_at) VALUES(?,?,?,?,?)",(farmer_code.strip() or None,name.strip(),phone.strip(),village.strip(),_now()))
        except sqlite3.IntegrityError as exc: raise ValueError("That farmer code is already in use.") from exc
        return cur.lastrowid

def list_farmers(db_path):
    with get_connection(db_path) as conn: return [dict(r) for r in conn.execute("SELECT * FROM farmers ORDER BY name")]

def add_collection(db_path,farmer_id,collection_date,quantity_litres,shift,fat_percent=None,snf_percent=None,notes=""):
    if float(quantity_litres)<=0: raise ValueError("Quantity must be greater than zero.")
    with get_connection(db_path) as conn:
        cur=conn.execute("INSERT INTO collections(farmer_id,collection_date,quantity_litres,shift,fat_percent,snf_percent,notes,created_at) VALUES(?,?,?,?,?,?,?,?)",(farmer_id,collection_date,float(quantity_litres),shift,fat_percent,snf_percent,notes,_now()))
        return cur.lastrowid

def list_collections(db_path,limit=200):
    with get_connection(db_path) as conn:
        rows=conn.execute("SELECT c.*,f.name AS farmer_name,f.farmer_code FROM collections c JOIN farmers f ON f.id=c.farmer_id ORDER BY c.collection_date DESC,c.id DESC LIMIT ?",(int(limit),))
        return [dict(r) for r in rows]

def add_quality_test(db_path,collection_id,sample_id,test_name,result_value,instrument="",operator="",workflow_status="Recorded - pending review",notes=""):
    with get_connection(db_path) as conn:
        cur=conn.execute("INSERT INTO quality_tests(collection_id,sample_id,test_name,result_value,instrument,operator,workflow_status,notes,created_at) VALUES(?,?,?,?,?,?,?,?,?)",(collection_id,sample_id.strip(),test_name,result_value.strip(),instrument,operator,workflow_status,notes,_now()))
        return cur.lastrowid

def list_quality_tests(db_path,limit=300):
    with get_connection(db_path) as conn:
        rows=conn.execute("SELECT q.*,c.collection_date,f.name AS farmer_name FROM quality_tests q JOIN collections c ON c.id=q.collection_id JOIN farmers f ON f.id=c.farmer_id ORDER BY q.id DESC LIMIT ?",(int(limit),))
        return [dict(r) for r in rows]

def add_batch(db_path,batch_code,batch_date,quantity_litres,status="Open",destination="",notes=""):
    if not batch_code.strip(): raise ValueError("Batch code is required.")
    if float(quantity_litres)<=0: raise ValueError("Batch quantity must be greater than zero.")
    with get_connection(db_path) as conn:
        try: cur=conn.execute("INSERT INTO batches(batch_code,batch_date,quantity_litres,status,destination,notes,created_at) VALUES(?,?,?,?,?,?,?)",(batch_code.strip(),batch_date,float(quantity_litres),status,destination,notes,_now()))
        except sqlite3.IntegrityError as exc: raise ValueError("Batch code already exists.") from exc
        return cur.lastrowid

def list_batches(db_path):
    with get_connection(db_path) as conn: return [dict(r) for r in conn.execute("SELECT * FROM batches ORDER BY batch_date DESC,id DESC")]

def create_payment(db_path,farmer_id,period_start,period_end,rate_per_litre,adjustment=0):
    if period_end<period_start: raise ValueError("Invalid payment period.")
    if float(rate_per_litre)<0: raise ValueError("Rate cannot be negative.")
    with get_connection(db_path) as conn:
        total=conn.execute("SELECT COALESCE(SUM(quantity_litres),0) AS litres FROM collections WHERE farmer_id=? AND collection_date BETWEEN ? AND ?",(farmer_id,period_start,period_end)).fetchone()["litres"]
        amount=round(float(total)*float(rate_per_litre)+float(adjustment),2)
        cur=conn.execute("INSERT INTO payments(farmer_id,period_start,period_end,total_litres,rate_per_litre,adjustment,amount,created_at) VALUES(?,?,?,?,?,?,?,?)",(farmer_id,period_start,period_end,float(total),float(rate_per_litre),float(adjustment),amount,_now()))
        return cur.lastrowid,float(total),amount

def list_payments(db_path):
    with get_connection(db_path) as conn:
        rows=conn.execute("SELECT p.*,f.name AS farmer_name FROM payments p JOIN farmers f ON f.id=p.farmer_id ORDER BY p.id DESC")
        return [dict(r) for r in rows]

def dashboard_summary(db_path):
    today=datetime.now().astimezone().date().isoformat()
    with get_connection(db_path) as conn:
        farmers=conn.execute("SELECT COUNT(*) n FROM farmers").fetchone()["n"]
        today_litres=conn.execute("SELECT COALESCE(SUM(quantity_litres),0) n FROM collections WHERE collection_date=?",(today,)).fetchone()["n"]
        total=conn.execute("SELECT COALESCE(SUM(quantity_litres),0) n FROM collections").fetchone()["n"]
        open_batches=conn.execute("SELECT COUNT(*) n FROM batches WHERE status IN ('Open','Held')").fetchone()["n"]
    return {"farmers":farmers,"today_litres":float(today_litres),"total_litres":float(total),"open_batches":open_batches}

init_db()
