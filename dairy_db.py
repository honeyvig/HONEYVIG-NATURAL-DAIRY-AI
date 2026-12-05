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


# Milestone 2: operational monitoring and traceability
def add_ops_schema(db_path="data/dairy.db"):
    with get_connection(db_path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS cooler_temperature_logs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recorded_at TEXT NOT NULL,
            temperature_c REAL NOT NULL,
            cooler_id TEXT NOT NULL DEFAULT 'BMC-01',
            sensor_or_method TEXT,
            operator TEXT,
            workflow_status TEXT NOT NULL DEFAULT 'Recorded - pending review',
            notes TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS equipment(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            location TEXT,
            installed_date TEXT,
            service_interval_days INTEGER NOT NULL DEFAULT 90,
            active INTEGER NOT NULL DEFAULT 1,
            notes TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS maintenance_records(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id INTEGER NOT NULL REFERENCES equipment(id),
            maintenance_date TEXT NOT NULL,
            maintenance_type TEXT NOT NULL,
            performed_by TEXT,
            next_due_date TEXT,
            downtime_minutes INTEGER NOT NULL DEFAULT 0,
            notes TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cleaning_records(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            area_or_equipment TEXT NOT NULL,
            cleaning_date TEXT NOT NULL,
            cleaning_type TEXT NOT NULL,
            method_or_sop TEXT,
            chemical_or_agent TEXT,
            concentration TEXT,
            contact_time_minutes REAL,
            performed_by TEXT,
            verified_by TEXT,
            workflow_status TEXT NOT NULL DEFAULT 'Recorded - pending verification',
            notes TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS batch_allocations(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            collection_id INTEGER NOT NULL REFERENCES collections(id),
            batch_id INTEGER NOT NULL REFERENCES batches(id),
            allocated_litres REAL NOT NULL CHECK(allocated_litres > 0),
            allocated_at TEXT NOT NULL,
            operator TEXT,
            notes TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_temp_recorded ON cooler_temperature_logs(recorded_at);
        CREATE INDEX IF NOT EXISTS idx_maintenance_due ON maintenance_records(next_due_date);
        CREATE INDEX IF NOT EXISTS idx_cleaning_date ON cleaning_records(cleaning_date);
        CREATE INDEX IF NOT EXISTS idx_alloc_collection ON batch_allocations(collection_id);
        CREATE INDEX IF NOT EXISTS idx_alloc_batch ON batch_allocations(batch_id);
        """)

def add_temperature_log(db_path, recorded_at, temperature_c, cooler_id="BMC-01",
                        sensor_or_method="", operator="", workflow_status="Recorded - pending review", notes=""):
    with get_connection(db_path) as conn:
        cur=conn.execute("""INSERT INTO cooler_temperature_logs
        (recorded_at,temperature_c,cooler_id,sensor_or_method,operator,workflow_status,notes,created_at)
        VALUES(?,?,?,?,?,?,?,?)""",(recorded_at,float(temperature_c),cooler_id.strip(),sensor_or_method,operator,workflow_status,notes,_now()))
        return cur.lastrowid

def list_temperature_logs(db_path, limit=300):
    with get_connection(db_path) as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM cooler_temperature_logs ORDER BY recorded_at DESC,id DESC LIMIT ?",(int(limit),))]

def add_equipment(db_path, equipment_code, name, location="", installed_date="", service_interval_days=90, notes=""):
    if not equipment_code.strip() or not name.strip(): raise ValueError("Equipment code and name are required.")
    if int(service_interval_days)<1: raise ValueError("Service interval must be at least one day.")
    with get_connection(db_path) as conn:
        try:
            cur=conn.execute("""INSERT INTO equipment(equipment_code,name,location,installed_date,service_interval_days,notes,created_at)
            VALUES(?,?,?,?,?,?,?)""",(equipment_code.strip(),name.strip(),location,installed_date,int(service_interval_days),notes,_now()))
        except sqlite3.IntegrityError as exc: raise ValueError("Equipment code already exists.") from exc
        return cur.lastrowid

def list_equipment(db_path, active_only=False):
    with get_connection(db_path) as conn:
        sql="SELECT * FROM equipment" + (" WHERE active=1" if active_only else "") + " ORDER BY name"
        return [dict(r) for r in conn.execute(sql)]

def add_maintenance_record(db_path, equipment_id, maintenance_date, maintenance_type,
                           performed_by="", next_due_date="", downtime_minutes=0, notes=""):
    if int(downtime_minutes)<0: raise ValueError("Downtime cannot be negative.")
    with get_connection(db_path) as conn:
        cur=conn.execute("""INSERT INTO maintenance_records
        (equipment_id,maintenance_date,maintenance_type,performed_by,next_due_date,downtime_minutes,notes,created_at)
        VALUES(?,?,?,?,?,?,?,?)""",(int(equipment_id),maintenance_date,maintenance_type,performed_by,next_due_date or None,int(downtime_minutes),notes,_now()))
        return cur.lastrowid

def list_maintenance_records(db_path, limit=300):
    with get_connection(db_path) as conn:
        rows=conn.execute("""SELECT m.*,e.equipment_code,e.name AS equipment_name FROM maintenance_records m
        JOIN equipment e ON e.id=m.equipment_id ORDER BY m.maintenance_date DESC,m.id DESC LIMIT ?""",(int(limit),))
        return [dict(r) for r in rows]

def add_cleaning_record(db_path, area_or_equipment, cleaning_date, cleaning_type, method_or_sop="",
                        chemical_or_agent="", concentration="", contact_time_minutes=None,
                        performed_by="", verified_by="", workflow_status="Recorded - pending verification", notes=""):
    if not area_or_equipment.strip(): raise ValueError("Area or equipment is required.")
    if contact_time_minutes is not None and float(contact_time_minutes)<0: raise ValueError("Contact time cannot be negative.")
    with get_connection(db_path) as conn:
        cur=conn.execute("""INSERT INTO cleaning_records
        (area_or_equipment,cleaning_date,cleaning_type,method_or_sop,chemical_or_agent,concentration,
         contact_time_minutes,performed_by,verified_by,workflow_status,notes,created_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",(area_or_equipment.strip(),cleaning_date,cleaning_type,method_or_sop,
        chemical_or_agent,concentration,contact_time_minutes,performed_by,verified_by,workflow_status,notes,_now()))
        return cur.lastrowid

def list_cleaning_records(db_path, limit=300):
    with get_connection(db_path) as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM cleaning_records ORDER BY cleaning_date DESC,id DESC LIMIT ?",(int(limit),))]

def allocate_collection_to_batch(db_path, collection_id, batch_id, allocated_litres, operator="", notes=""):
    qty=float(allocated_litres)
    if qty<=0: raise ValueError("Allocated quantity must be greater than zero.")
    with get_connection(db_path) as conn:
        collection=conn.execute("SELECT quantity_litres FROM collections WHERE id=?",(int(collection_id),)).fetchone()
        batch=conn.execute("SELECT quantity_litres FROM batches WHERE id=?",(int(batch_id),)).fetchone()
        if collection is None: raise ValueError("Collection record was not found.")
        if batch is None: raise ValueError("Batch record was not found.")
        used_collection=conn.execute("SELECT COALESCE(SUM(allocated_litres),0) n FROM batch_allocations WHERE collection_id=?",(int(collection_id),)).fetchone()["n"]
        used_batch=conn.execute("SELECT COALESCE(SUM(allocated_litres),0) n FROM batch_allocations WHERE batch_id=?",(int(batch_id),)).fetchone()["n"]
        if used_collection+qty>collection["quantity_litres"]+1e-9:
            raise ValueError("Allocation exceeds the collection's unallocated quantity.")
        if used_batch+qty>batch["quantity_litres"]+1e-9:
            raise ValueError("Allocation exceeds the batch's remaining capacity.")
        cur=conn.execute("""INSERT INTO batch_allocations(collection_id,batch_id,allocated_litres,allocated_at,operator,notes)
        VALUES(?,?,?,?,?,?)""",(int(collection_id),int(batch_id),qty,_now(),operator,notes))
        return cur.lastrowid

def list_batch_allocations(db_path, limit=500):
    with get_connection(db_path) as conn:
        rows=conn.execute("""SELECT a.*,c.collection_date,c.quantity_litres AS collection_litres,
        f.name AS farmer_name,b.batch_code,b.batch_date,b.quantity_litres AS batch_litres
        FROM batch_allocations a JOIN collections c ON c.id=a.collection_id
        JOIN farmers f ON f.id=c.farmer_id JOIN batches b ON b.id=a.batch_id
        ORDER BY a.id DESC LIMIT ?""",(int(limit),))
        return [dict(r) for r in rows]

# Ensure new tables are created for existing installations as well as fresh databases.
add_ops_schema()
