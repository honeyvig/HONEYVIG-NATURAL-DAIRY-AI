import pandas as pd
import streamlit as st
from datetime import date
from dairy_db import add_collection, add_farmer, add_quality_test, add_batch, create_payment, dashboard_summary, get_connection, list_batches, list_collections, list_farmers, list_quality_tests, list_payments, add_temperature_log, list_temperature_logs, add_equipment, list_equipment, add_maintenance_record, list_maintenance_records, add_cleaning_record, list_cleaning_records, allocate_collection_to_batch, list_batch_allocations

st.set_page_config(page_title="HONEYVIG Natural Dairy AI", page_icon="🥛", layout="wide")
st.title("🥛 HONEYVIG NATURAL DAIRY AI")
st.caption("Local-first dairy collection and traceability MVP • Pilot planning build")
st.warning("This software records operational data. It does not certify milk safety, replace laboratory testing, or make autonomous acceptance/release decisions.")
DB_PATH = "data/dairy.db"

with st.sidebar:
    st.header("Pilot settings")
    st.write("Reference capacity: **500 L/day**")
    st.write("Storage: **Local SQLite database**")
    st.caption("Back up the data folder regularly. Do not store passwords, payment credentials, or unnecessary personal information.")

summary = dashboard_summary(DB_PATH)
c1,c2,c3,c4 = st.columns(4)
c1.metric("Registered farmers", summary["farmers"])
c2.metric("Today's milk", f'{summary["today_litres"]:.1f} L')
c3.metric("Total recorded milk", f'{summary["total_litres"]:.1f} L')
c4.metric("Open / held batches", summary["open_batches"])

tabs = st.tabs(["Dashboard","Farmers","Milk collection","Quality records","Batches","Payments","Reports","Cooler monitoring","Equipment & maintenance","Cleaning records","Batch traceability"])
with tabs[0]:
    st.subheader("Daily collection overview")
    recent = list_collections(DB_PATH, limit=100)
    if recent:
        df = pd.DataFrame(recent)
        df["collection_date"] = pd.to_datetime(df["collection_date"])
        daily = df.groupby(df["collection_date"].dt.date, as_index=False)["quantity_litres"].sum()
        daily.columns = ["Date","Litres"]
        st.bar_chart(daily.set_index("Date"))
        st.dataframe(df.head(20), use_container_width=True, hide_index=True)
    else:
        st.info("No milk collection records yet. Register a farmer and add the first collection.")
    st.subheader("Operational reminders")
    st.markdown("- Record calibration and cleaning using documented procedures.\n- Hold questionable deliveries for authorized review and confirmatory testing.\n- Maintain batch links and dispatch records.")

with tabs[1]:
    st.subheader("Register farmer / supplier")
    with st.form("farmer_form", clear_on_submit=True):
        name=st.text_input("Farmer / supplier name *")
        phone=st.text_input("Phone (optional)")
        village=st.text_input("Village")
        code=st.text_input("Farmer code (optional)")
        submitted=st.form_submit_button("Save farmer")
        if submitted:
            if not name.strip(): st.error("Name is required.")
            else:
                try: st.success(f"Farmer saved. ID: {add_farmer(DB_PATH,name.strip(),phone.strip(),village.strip(),code.strip())}")
                except ValueError as exc: st.error(str(exc))
    farmers=list_farmers(DB_PATH)
    if farmers: st.dataframe(pd.DataFrame(farmers),use_container_width=True,hide_index=True)
    else: st.info("No farmers registered.")

with tabs[2]:
    st.subheader("Record milk collection")
    farmers=list_farmers(DB_PATH)
    if not farmers: st.info("Register at least one farmer before entering a collection.")
    else:
        opts={f'{f["farmer_code"] or f["id"]} — {f["name"]}':f["id"] for f in farmers}
        with st.form("collection_form",clear_on_submit=True):
            who=st.selectbox("Farmer",list(opts))
            col_date=st.date_input("Collection date",value=date.today())
            litres=st.number_input("Quantity (litres)",min_value=0.01,max_value=100000.0,value=10.0,step=0.5)
            shift=st.selectbox("Shift",["Morning","Evening","Other"])
            fat=st.number_input("Fat % (0 if not measured)",min_value=0.0,max_value=20.0,value=0.0,step=0.1)
            snf=st.number_input("SNF % (0 if not measured)",min_value=0.0,max_value=20.0,value=0.0,step=0.1)
            notes=st.text_input("Notes")
            save=st.form_submit_button("Save collection")
            if save:
                rid=add_collection(DB_PATH,opts[who],col_date.isoformat(),litres,shift,fat or None,snf or None,notes)
                st.success(f"Collection saved. Record ID: {rid}")
    records=list_collections(DB_PATH,limit=200)
    if records: st.dataframe(pd.DataFrame(records),use_container_width=True,hide_index=True)

with tabs[3]:
    st.subheader("Record a quality screening result")
    st.caption("Record measured results; this is not a safety certificate.")
    collections=list_collections(DB_PATH,limit=500)
    if not collections: st.info("Add a collection record first.")
    else:
        opts={f'#{x["id"]} • {x["farmer_name"]} • {x["quantity_litres"]} L • {x["collection_date"]}':x["id"] for x in collections}
        with st.form("quality_form",clear_on_submit=True):
            coll=st.selectbox("Related collection",list(opts))
            sample=st.text_input("Sample ID")
            test=st.selectbox("Test / parameter",["Fat","SNF","Temperature","Acidity","Alcohol test","Antibiotic screening","Adulterant screening","Other"])
            result=st.text_input("Result and unit (e.g. 4.1 %)")
            instrument=st.text_input("Instrument / method")
            operator=st.text_input("Operator")
            status=st.selectbox("Workflow status",["Recorded - pending review","Within site criteria - human reviewed","Hold - human review required","Referred for confirmatory test"])
            notes=st.text_input("Notes / criteria reference")
            save=st.form_submit_button("Save quality record")
            if save:
                if not sample.strip() or not result.strip(): st.error("Sample ID and result are required.")
                else: st.success(f"Quality record saved. ID: {add_quality_test(DB_PATH,opts[coll],sample,test,result,instrument,operator,status,notes)}")
    quality=list_quality_tests(DB_PATH,limit=300)
    if quality: st.dataframe(pd.DataFrame(quality),use_container_width=True,hide_index=True)

with tabs[4]:
    st.subheader("Milk batch traceability")
    with st.form("batch_form",clear_on_submit=True):
        code=st.text_input("Unique batch code")
        bdate=st.date_input("Batch date",value=date.today(),key="batch_date")
        qty=st.number_input("Batch quantity (litres)",min_value=0.01,value=100.0,step=1.0,key="batch_qty")
        status=st.selectbox("Status",["Open","Held","Dispatched","Rejected"])
        destination=st.text_input("Destination / buyer (optional)")
        notes=st.text_input("Notes")
        save=st.form_submit_button("Create batch")
        if save:
            try: st.success(f"Batch created. ID: {add_batch(DB_PATH,code,bdate.isoformat(),qty,status,destination,notes)}")
            except ValueError as exc: st.error(str(exc))
    batches=list_batches(DB_PATH)
    if batches: st.dataframe(pd.DataFrame(batches),use_container_width=True,hide_index=True)
    st.caption("Collection-to-batch allocation is not yet automated. Maintain a documented manual linkage.")

with tabs[5]:
    st.subheader("Farmer payment calculation")
    st.caption("Quantity × rate statement only; no bank transfer is performed.")
    farmers=list_farmers(DB_PATH)
    if farmers:
        opts={f'{f["id"]} — {f["name"]}':f["id"] for f in farmers}
        with st.form("payment_form",clear_on_submit=True):
            farmer=st.selectbox("Farmer",list(opts))
            start=st.date_input("Period start",value=date.today().replace(day=1))
            end=st.date_input("Period end",value=date.today())
            rate=st.number_input("Approved rate (₹/L)",min_value=0.0,value=40.0,step=0.5)
            adjustment=st.number_input("Adjustment (₹; negative for deduction)",value=0.0,step=1.0)
            save=st.form_submit_button("Calculate and save statement")
            if save:
                if end<start: st.error("Period end must be on or after period start.")
                else:
                    pid,volume,amount=create_payment(DB_PATH,opts[farmer],start.isoformat(),end.isoformat(),rate,adjustment)
                    st.success(f"Statement #{pid}: {volume:.2f} L • ₹{amount:.2f}")
    payments=list_payments(DB_PATH)
    if payments: st.dataframe(pd.DataFrame(payments),use_container_width=True,hide_index=True)


with tabs[7]:
    st.subheader("Bulk milk cooler temperature log")
    st.caption("Enter readings from a calibrated device or documented manual method. Configure site-specific limits with the responsible dairy/food-safety professional; this screen does not determine milk safety.")
    with st.form("temperature_form", clear_on_submit=True):
        tdate=st.date_input("Reading date",value=date.today(),key="temp_date")
        ttime=st.time_input("Reading time",key="temp_time")
        cooler=st.text_input("Cooler ID",value="BMC-01")
        temp=st.number_input("Temperature (°C)",value=4.0,step=0.1,format="%.2f")
        method=st.text_input("Sensor / thermometer / method")
        operator=st.text_input("Operator",key="temp_operator")
        tstatus=st.selectbox("Review status",["Recorded - pending review","Reviewed by authorized person","Action required - human review"])
        tnotes=st.text_input("Notes / action taken")
        save=st.form_submit_button("Save temperature reading")
        if save:
            rid=add_temperature_log(DB_PATH,f"{tdate.isoformat()} {ttime.strftime('%H:%M:%S')}",temp,cooler,method,operator,tstatus,tnotes)
            st.success(f"Temperature log saved. ID: {rid}")
    logs=list_temperature_logs(DB_PATH)
    if logs: st.dataframe(pd.DataFrame(logs),use_container_width=True,hide_index=True)
    else: st.info("No cooler readings recorded.")

with tabs[8]:
    st.subheader("Equipment register")
    with st.form("equipment_form",clear_on_submit=True):
        ecode=st.text_input("Equipment code")
        ename=st.text_input("Equipment name")
        elocation=st.text_input("Location")
        installed=st.date_input("Installation date",value=date.today(),key="installed_date")
        interval=st.number_input("Planned service interval (days)",min_value=1,max_value=3650,value=90)
        enotes=st.text_input("Equipment notes")
        save=st.form_submit_button("Register equipment")
        if save:
            try: st.success(f"Equipment registered. ID: {add_equipment(DB_PATH,ecode,ename,elocation,installed.isoformat(),interval,enotes)}")
            except ValueError as exc: st.error(str(exc))
    equipment=list_equipment(DB_PATH)
    if equipment: st.dataframe(pd.DataFrame(equipment),use_container_width=True,hide_index=True)
    st.divider()
    st.subheader("Maintenance history")
    active_equipment=list_equipment(DB_PATH,active_only=True)
    if active_equipment:
        eopts={f'{x["equipment_code"]} — {x["name"]}':x["id"] for x in active_equipment}
        with st.form("maintenance_form",clear_on_submit=True):
            selected=st.selectbox("Equipment",list(eopts))
            mdate=st.date_input("Maintenance date",value=date.today(),key="maintenance_date")
            mtype=st.selectbox("Maintenance type",["Preventive service","Corrective repair","Calibration","Inspection","Other"])
            performer=st.text_input("Technician / service provider")
            nextdue=st.date_input("Next due date",value=date.today(),key="maintenance_due")
            downtime=st.number_input("Downtime (minutes)",min_value=0,value=0)
            mnotes=st.text_input("Work performed / parts / reference")
            save=st.form_submit_button("Save maintenance record")
            if save:
                mid=add_maintenance_record(DB_PATH,eopts[selected],mdate.isoformat(),mtype,performer,nextdue.isoformat(),downtime,mnotes)
                st.success(f"Maintenance record saved. ID: {mid}")
    else: st.info("Register equipment before adding maintenance records.")
    maint=list_maintenance_records(DB_PATH)
    if maint: st.dataframe(pd.DataFrame(maint),use_container_width=True,hide_index=True)

with tabs[9]:
    st.subheader("Cleaning and sanitation log")
    st.caption("Use the approved site SOP and chemical-manufacturer instructions. Record the actual agent, concentration, contact time, performer and verifier; do not infer that a record proves sanitation effectiveness.")
    with st.form("cleaning_form",clear_on_submit=True):
        area=st.text_input("Area / equipment cleaned")
        cdate=st.date_input("Cleaning date",value=date.today(),key="cleaning_date")
        ctype=st.selectbox("Cleaning type",["Routine cleaning","CIP cycle","Pre-operation sanitation","Post-operation sanitation","Deep cleaning","Other"])
        sop=st.text_input("SOP / method reference")
        chemical=st.text_input("Cleaning agent / chemical")
        concentration=st.text_input("Concentration (as measured / specified)")
        contact=st.number_input("Contact time (minutes)",min_value=0.0,value=0.0,step=0.5)
        performer=st.text_input("Performed by",key="clean_performer")
        verifier=st.text_input("Verified by")
        cstatus=st.selectbox("Record status",["Recorded - pending verification","Verified by authorized person","Correction required"])
        cnotes=st.text_input("Rinse / inspection / deviation notes")
        save=st.form_submit_button("Save cleaning record")
        if save:
            try:
                cid=add_cleaning_record(DB_PATH,area,cdate.isoformat(),ctype,sop,chemical,concentration,contact,performer,verifier,cstatus,cnotes)
                st.success(f"Cleaning record saved. ID: {cid}")
            except ValueError as exc: st.error(str(exc))
    clean=list_cleaning_records(DB_PATH)
    if clean: st.dataframe(pd.DataFrame(clean),use_container_width=True,hide_index=True)
    else: st.info("No cleaning records yet.")

with tabs[10]:
    st.subheader("Collection-to-batch allocation")
    st.caption("Allocations are quantity-based traceability links. Reconcile physical measurements, losses, processing yields and inventory separately.")
    collections=list_collections(DB_PATH,limit=1000)
    batches=list_batches(DB_PATH)
    if collections and batches:
        copt={f'#{x["id"]} • {x["farmer_name"]} • {x["collection_date"]} • {x["quantity_litres"]} L':x["id"] for x in collections}
        bopt={f'{x["batch_code"]} • {x["batch_date"]} • {x["quantity_litres"]} L • {x["status"]}':x["id"] for x in batches}
        with st.form("allocation_form",clear_on_submit=True):
            csel=st.selectbox("Source collection",list(copt))
            bsel=st.selectbox("Destination batch",list(bopt))
            allocated=st.number_input("Allocated quantity (L)",min_value=0.01,value=1.0,step=0.5)
            aoperator=st.text_input("Operator",key="allocation_operator")
            anotes=st.text_input("Allocation notes")
            save=st.form_submit_button("Allocate to batch")
            if save:
                try:
                    aid=allocate_collection_to_batch(DB_PATH,copt[csel],bopt[bsel],allocated,aoperator,anotes)
                    st.success(f"Allocation saved. ID: {aid}")
                except ValueError as exc: st.error(str(exc))
    else:
        st.info("Add at least one collection and one batch before creating an allocation.")
    allocations=list_batch_allocations(DB_PATH)
    if allocations: st.dataframe(pd.DataFrame(allocations),use_container_width=True,hide_index=True)
    else: st.info("No allocation links recorded.")

with tabs[6]:
    st.subheader("Export records")
    conn=get_connection(DB_PATH)
    for table in ["farmers","collections","quality_tests","batches","payments","cooler_temperature_logs","equipment","maintenance_records","cleaning_records","batch_allocations"]:
        df=pd.read_sql_query(f"SELECT * FROM {table} ORDER BY id DESC",conn)
        st.download_button(f"Download {table}.csv",df.to_csv(index=False).encode("utf-8"),file_name=f"{table}.csv",mime="text/csv",key=f"dl_{table}")
    conn.close()
    st.info("Store exported operational data securely and follow your retention and privacy policy.")
