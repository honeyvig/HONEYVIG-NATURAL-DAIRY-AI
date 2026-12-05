# MVP Setup and User Guide

## Requirements
- Windows 10/11
- Python 3.10 or newer
- Internet connection for first dependency installation

## Run on Windows
1. Clone or download this repository.
2. Open the project folder.
3. Double-click run.bat.
4. Wait for packages to install.
5. Streamlit opens the dashboard. If it does not, use the local URL shown in the terminal, usually http://localhost:8501.

## First-use sequence
1. Register suppliers in Farmers.
2. Record deliveries in Milk collection.
3. Link sample results in Quality records.
4. Create batch identifiers in Batches.
5. Calculate statements in Payments using an authorized rate.
6. Export CSV files in Reports.

## Local data and backup
The SQLite database is stored at data/dairy.db. Stop the application before copying the database for a simple backup. The data folder is excluded from Git.

## Current MVP limitations
- No login or multi-user authorization; use only on a trusted local computer.
- No automatic instrument integration.
- No automatic collection-to-batch allocation.
- No payment gateway or bank transfer.
- No validated food-safety rules or laboratory integration.
- No cloud synchronization or encrypted backup implementation.
- No AI model makes safety or veterinary decisions.

Do not expose Streamlit to the public internet until authentication, authorization, transport security, deployment hardening, backup, and privacy controls are implemented and reviewed.


## Milestone 2: Smart Dairy Operations

The application now includes four additional operational areas:

1. **Cooler monitoring:** record timestamp, cooler ID, temperature, measurement method, operator, review status, and notes. These are manual records; no sensor or PLC integration is included.
2. **Equipment and maintenance:** register equipment with a unique code, location, installation date and service interval. Record preventive service, repair, calibration, inspection, technician, downtime and next due date.
3. **Cleaning records:** record area/equipment, cleaning type, SOP reference, chemical/agent, concentration, contact time, performer, verifier and workflow status. Follow the approved site SOP and chemical-manufacturer instructions.
4. **Batch traceability:** allocate quantities from a collection record to a batch. The application rejects allocations that exceed the source collection quantity or destination batch capacity. Multiple collections can contribute to a batch, and one collection can be split across batches.

The Reports tab can export the new operational tables as CSV files.

### Important limitations

- Temperature thresholds and cleaning acceptance criteria are not configured as universal values. Have the responsible qualified professional define site-specific procedures and limits.
- No automatic temperature sensor, alert service, calibration verification, cleaning validation, or laboratory integration is included.
- Allocation is a quantity ledger, not a complete mass-balance system. It does not model processing losses, transfers, yields, returns or inventory adjustments.
- Existing deployments keep their SQLite database; the new tables are created automatically when the app starts.
- Keep this prototype on a trusted local computer. Authentication, role permissions, immutable audit logs and encrypted backups are still required before multi-user or production deployment.
