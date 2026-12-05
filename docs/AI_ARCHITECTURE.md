# AI and Software Architecture

## 1. Architecture goals

The software should work during internet interruptions, preserve auditable records, synchronize safely when connectivity returns, and keep safety-critical decisions under authorized human control.

## 2. Proposed logical architecture

```text
Android collection app (Flutter)
  |-- Local encrypted database / offline queue
  |-- Role-based operator workflows
  |-- Device connection layer (where supported)
  |
  v
API service (FastAPI)
  |-- Authentication and authorization
  |-- Validation and business rules
  |-- Audit events
  |-- Sync and conflict handling
  |
  +--> PostgreSQL central database
  +--> Object storage for approved documents (optional)
  +--> Analytics and reporting jobs
  +--> Alert service (SMS/email/push provider selected later)
  |
  v
AI decision-support layer
  |-- Descriptive analytics and anomaly flags
  |-- Forecasting after data-quality review
  |-- Retrieval over approved SOPs and project documents
  |-- Human review queue and explanation
```

This is a proposed design, not an implemented or tested system.

## 3. Suggested technology choices

| Layer | Candidate |
|---|---|
| Mobile | Flutter / Android |
| API | Python FastAPI |
| Local persistence | SQLite with encryption strategy appropriate to the selected platform |
| Central persistence | PostgreSQL |
| Analytics | Python, pandas, scikit-learn; evaluate XGBoost only when justified |
| Knowledge retrieval | Retrieval-augmented generation over approved documents |
| Device integration | BLE, serial, or MQTT only where equipment supports documented interfaces |
| Deployment | Local hub computer or managed cloud service, depending on connectivity and support |
| Monitoring | Structured logs, backups, health checks, and alerting |

## 4. Core data domains

- Farmer and supplier profiles
- Animal records, where necessary and lawfully collected
- Collection events and measured quantities
- Sample and quality-test records
- Equipment, calibration, and maintenance records
- Milk batches, storage, transfer, and dispatch events
- Payments, adjustments, and reconciliation
- Temperature and power telemetry
- User roles, consent, audit events, and incident records

Use stable IDs for suppliers, samples, batches, devices, and transactions. Store timestamps with timezone information and preserve the original event time separately from server receipt time where offline synchronization is used.

## 5. Offline synchronization

1. Each device creates a unique event ID before saving a transaction.
2. Transactions are persisted locally before the app reports success.
3. A durable outbox sends unsynchronized events when a connection is available.
4. The API validates schema, authorization, idempotency key, and business rules.
5. Server acknowledgements mark events synchronized.
6. Conflicts are surfaced for authorized review; never silently overwrite financial or quality records.
7. Maintain append-only audit events for corrections, including who changed what, when, and why.

## 6. AI use cases and boundaries

### Appropriate initial use cases
- Daily/weekly volume summaries
- Detecting unusual changes in collection volume for human review
- Cooler-temperature trend alerts
- Identifying missing calibration or cleaning records
- Forecasting intake only after enough representative data is collected
- Searching approved SOPs and equipment manuals with citations
- Drafting operational reports for staff review

### Not permitted as autonomous actions
- Automatically declaring a milk batch safe or unsafe
- Replacing confirmatory laboratory testing
- Diagnosing or prescribing animal treatment
- Changing a farmer's payment without an auditable, approved rule
- Deleting or silently altering source measurements

## 7. Model governance

For every model or rule, record purpose, input fields, version, training/evaluation data period, known limitations, owner, review date, and performance measures. Check for missing data, device drift, seasonality, supplier mix changes, and false alerts. Keep a human review status separate from the model's suggested status.

## 8. Security and privacy

- Use individual accounts and least-privilege roles.
- Protect data in transit and at rest.
- Keep secrets out of source control; use environment variables or a secret manager.
- Back up local and central data and test restoration.
- Log access to sensitive farmer and payment records.
- Collect only data required for the operating purpose.
- Define retention, consent, export, correction, and deletion procedures.
- Never commit real personal data, credentials, API keys, or payment information to this repository.

## 9. Suggested MVP sequence

1. Farmer registry and role management
2. Milk collection and weighing records
3. Offline queue and synchronization
4. Daily reports and payment calculation preview
5. Quality-test capture and batch traceability
6. Cooler telemetry and threshold alerts
7. Audit exports and backup/restore
8. Analytics after data quality and operating procedures are established
