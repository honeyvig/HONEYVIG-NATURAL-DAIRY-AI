# Pilot Acceptance and Validation Tests

## Purpose

Use this checklist to decide whether the pilot is ready for controlled operation. Fill in the actual equipment specifications, test methods, acceptance limits, responsible person, and evidence before testing. Do not invent pass limits: obtain them from applicable regulations, validated methods, contracts, and manufacturer documentation.

## A. Facility and hygiene

- [ ] Approved layout and hygienic flow reviewed by competent professionals
- [ ] Potable/process water quality verified as required
- [ ] Drainage, handwashing, pest control, ventilation, and waste handling checked
- [ ] Cleaning and sanitation SOPs approved and staff trained
- [ ] Rejected/held milk segregation and disposal procedure documented
- [ ] Emergency contacts and incident procedures displayed

## B. Weighing and collection

- [ ] Scale identity, capacity, accuracy, and verification documented
- [ ] Test weights or approved verification procedure available
- [ ] Supplier identity and transaction traceability tested
- [ ] Duplicate/offline transaction handling tested
- [ ] Quantity correction requires authorization and audit reason
- [ ] Printed/exported receipt reconciles with database

## C. Sampling and quality screening

- [ ] Sampling SOP and sample identification tested
- [ ] Instrument manuals and calibration records available
- [ ] Operator competency documented
- [ ] Test method, units, limits, and interpretation recorded
- [ ] Positive/negative controls or method checks completed where applicable
- [ ] Out-of-range result triggers hold/escalation workflow
- [ ] Confirmatory laboratory referral process tested
- [ ] No device is represented as detecting every hazard or contaminant

## D. Cooling and cold chain

- [ ] Cooler model, rated capacity, materials, and warranty verified
- [ ] Vendor commissioning and cooling performance test witnessed
- [ ] Temperature probes checked against a traceable reference
- [ ] Probe location and logging interval documented
- [ ] Alarm threshold and escalation contacts approved
- [ ] Power interruption and recovery test completed safely
- [ ] Cleaning and maintenance procedures documented

## E. Software and data

- [ ] Role-based access tested for operator, supervisor, and administrator
- [ ] App creates records while offline
- [ ] Sync resumes after network restoration
- [ ] Duplicate events do not create duplicate payments or batches
- [ ] Conflicting edits are flagged for review
- [ ] Corrections preserve original value, user, timestamp, and reason
- [ ] Backup and restore test completed
- [ ] Data export and reconciliation tested
- [ ] No production secrets or personal data are stored in Git

## F. Power and electrical safety

- [ ] Load survey and motor starting-current assessment completed
- [ ] PV, inverter, battery, generator, and grid design approved
- [ ] Earthing and protective devices tested by qualified electrician
- [ ] Changeover and anti-backfeed protections verified
- [ ] Battery installation and ventilation follow manufacturer requirements
- [ ] Generator exhaust, fuel storage, and fire precautions reviewed
- [ ] Safe shutdown and emergency isolation demonstrated

## G. AI and analytics

- [ ] AI features disabled until data quality and intended use are approved
- [ ] Alerts show source measurements and reason for flag
- [ ] Human review is required for consequential actions
- [ ] Model/rule version and evaluation evidence recorded
- [ ] False positives and false negatives are tracked
- [ ] No automated food-safety release or veterinary diagnosis occurs

## H. Sign-off record

| Field | Record |
|---|---|
| Site | |
| Test date | |
| Equipment/vendor | |
| Test procedure and version | |
| Acceptance criteria source | |
| Evidence location | |
| Deviations and corrective actions | |
| Tested by | |
| Reviewed by | |
| Final decision | Pending / Pass / Conditional / Fail |

A pilot should begin only after critical safety, regulatory, equipment, and operator-training gaps have been resolved and documented.
