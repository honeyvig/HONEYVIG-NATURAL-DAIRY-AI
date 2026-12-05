import pytest
from dairy_db import init_db,add_farmer,add_collection,list_farmers,add_batch,create_payment,dashboard_summary

@pytest.fixture
def db(tmp_path):
    path=str(tmp_path/"test.db")
    init_db(path)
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
