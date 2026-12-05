import pytest
from dairy_db import init_db,add_ops_schema,add_farmer,add_collection,list_farmers,add_batch,create_payment,dashboard_summary,add_temperature_log,list_temperature_logs,add_equipment,add_maintenance_record,list_maintenance_records,add_cleaning_record,list_cleaning_records,allocate_collection_to_batch,list_batch_allocations

@pytest.fixture
def db(tmp_path):
    path=str(tmp_path/"test.db")
    init_db(path)
    add_ops_schema(path)
    return path

def test_farmer_and_collection(db):
    fid=add_farmer(db,"Test Farmer",village="Test Village")
    add_collection(db,fid,"2026-12-05",12.5,"Morning")
    assert len(list_farmers(db))==1
    assert dashboard_summary(db)["total_litres"]==pytest.approx(12.5)

def test_duplicate_farmer_code_rejected(db):
    add_farmer(db,"A",farmer_code="F001")
    with pytest.raises(ValueError): add_farmer(db,"B",farmer_code="F001")

def test_duplicate_batch_rejected(db):
    add_batch(db,"B001","2026-12-05",100)
    with pytest.raises(ValueError): add_batch(db,"B001","2026-12-05",50)

def test_payment_calculation(db):
    fid=add_farmer(db,"Test Farmer")
    add_collection(db,fid,"2026-12-05",10,"Morning")
    pid,litres,amount=create_payment(db,fid,"2026-12-01","2026-12-31",40,5)
    assert pid>0
    assert litres==pytest.approx(10)
    assert amount==pytest.approx(405)


def test_temperature_log_and_equipment_maintenance(db):
    add_temperature_log(db,"2026-12-05 08:00:00",4.2,operator="Operator A")
    assert list_temperature_logs(db)[0]["temperature_c"]==pytest.approx(4.2)
    eid=add_equipment(db,"PUMP-01","Milk transfer pump",service_interval_days=30)
    add_maintenance_record(db,eid,"2026-12-05","Preventive service",next_due_date="2027-01-04")
    assert list_maintenance_records(db)[0]["equipment_code"]=="PUMP-01"

def test_cleaning_record(db):
    add_cleaning_record(db,"Bulk milk cooler","2026-12-05","Routine cleaning",
                        method_or_sop="SOP-CLEAN-01",chemical_or_agent="Approved detergent",
                        contact_time_minutes=5,performed_by="Operator")
    assert list_cleaning_records(db)[0]["area_or_equipment"]=="Bulk milk cooler"

def test_batch_allocation_limits_and_traceability(db):
    fid=add_farmer(db,"Traceability Farmer")
    cid=add_collection(db,fid,"2026-12-05",20,"Morning")
    bid=add_batch(db,"TRACE-001","2026-12-05",15)
    allocate_collection_to_batch(db,cid,bid,10,operator="Operator")
    assert list_batch_allocations(db)[0]["allocated_litres"]==pytest.approx(10)
    with pytest.raises(ValueError):
        allocate_collection_to_batch(db,cid,bid,6)
    bid2=add_batch(db,"TRACE-002","2026-12-05",30)
    allocate_collection_to_batch(db,cid,bid2,10)
    with pytest.raises(ValueError):
        allocate_collection_to_batch(db,cid,bid2,0.1)
