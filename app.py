import pandas as pd
import streamlit as st
from datetime import date
from dairy_db import add_collection, add_farmer, add_quality_test, add_batch, create_payment, dashboard_summary, get_connection, list_batches, list_collections, list_farmers, list_quality_tests, list_payments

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

tabs = st.tabs(["Dashboard","Farmers","Milk collection","Quality records","Batches","Payments","Reports"])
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

with tabs[6]:
    st.subheader("Export records")
    conn=get_connection(DB_PATH)
    for table in ["farmers","collections","quality_tests","batches","payments"]:
        df=pd.read_sql_query(f"SELECT * FROM {table} ORDER BY id DESC",conn)
        st.download_button(f"Download {table}.csv",df.to_csv(index=False).encode("utf-8"),file_name=f"{table}.csv",mime="text/csv",key=f"dl_{table}")
    conn.close()
    st.info("Store exported operational data securely and follow your retention and privacy policy.")
