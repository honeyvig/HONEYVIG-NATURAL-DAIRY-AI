# HONEYVIG NATURAL DAIRY AI

**An offline-first, AI-assisted dairy collection and quality-management platform for village milk hubs.**

[![Support HoneyVig](https://img.shields.io/badge/Support-HoneyVig-blue?style=for-the-badge&logo=razorpay)](https://razorpay.me/@honeyvig?amount=LaORF0cOqXzXsYKdgu1fsg%3D%3D)

Project status: **Planning and pilot-design stage; initial local software MVP scaffold added.** The repository contains a preliminary concept, engineering blueprint, and starter application. It is not evidence of a commissioned, validated, or deployed dairy facility.

## Vision

Build a modular dairy-hub system that combines milk collection records, quality screening, cold-chain monitoring, farmer payments, traceability, energy monitoring, and decision-support analytics. The first reference deployment is a **500-litre-per-day village hub in Punjab, India**. The design is intended to be adaptable to other regions after local regulatory, utility, equipment, and operating requirements are assessed.

## Working software MVP

A first Python/Streamlit + SQLite starter application is included:

- Farmer/supplier registration
- Milk collection records, shift, quantity, optional fat/SNF values
- Quality screening record capture linked to collection records
- Basic milk batch register
- Quantity × approved rate farmer payment statement calculation
- Dashboard summaries and CSV exports
- Cooler temperature log capture with human review status
- Equipment register and preventive/corrective maintenance history
- Cleaning and sanitation activity records
- Quantity-limited collection-to-batch allocation links
- Windows launcher: run.bat

**Run locally:** Install Python 3.10+, download/clone this repository, and run run.bat on Windows. Alternatively run: python -m pip install -r requirements.txt followed by streamlit run app.py.

See [MVP user guide](docs/MVP_USER_GUIDE.md) for setup and limitations. The MVP is a local prototype and has not been represented as production-ready or independently validated. It currently has no login, no instrument integration, no cloud synchronization, no sensor/PLC integration, no automatic safety decisions, and no payment gateway. Milestone 2 adds manual cooler readings, equipment/maintenance logs, cleaning records, and quantity-limited collection-to-batch traceability.

## What the wider project covers

- Farmer, supplier, and animal records
- Daily milk collection, weighing, and transaction records
- Milk-quality screening records with instrument, operator, calibration, and timestamp
- Batch identification and traceability
- Bulk milk cooler temperature monitoring and alerting
- Offline-first Android collection workflow with later synchronization
- Farmer payment calculations and auditable statements
- Solar, battery, grid, and generator energy monitoring
- Dashboards and explainable operational analytics
- Human-reviewed AI assistance for trends, alerts, and knowledge retrieval

## Initial reference assumptions

| Item | Preliminary assumption |
|---|---|
| Location | Punjab, India |
| Hub throughput | 500 L/day |
| Operating days | 26 days/month (planning assumption) |
| Monthly volume | 13,000 L/month at the assumed throughput |
| Building | Approximately 48–60 m²; final layout by qualified designer |
| Cooling | Approximately 500 L SS304 bulk milk cooler; vendor sizing required |
| Power | Solar-assisted with battery and generator/grid backup |
| Software | Current MVP: Streamlit + SQLite; proposed future: Flutter/Android, FastAPI, PostgreSQL |
| AI | Human-supervised analytics and retrieval; no autonomous food-safety release |

All capacities, costs, equipment selections, and layouts are preliminary planning inputs. Obtain site-specific quotations and professional engineering review before procurement or construction.

## Repository guide

- [Engineering plan](docs/ENGINEERING_PLAN.md)
- [AI and software architecture](docs/AI_ARCHITECTURE.md)
- [Pilot acceptance and validation checklist](docs/PILOT_ACCEPTANCE_TESTS.md)
- [Procurement and commissioning checklist](docs/PROCUREMENT_CHECKLIST.md)
- [Project article draft](docs/PROJECT_ARTICLE.md)
- [MVP user guide](docs/MVP_USER_GUIDE.md)
- [MVP software validation checklist](docs/MVP_TESTS.md)

## Safety, quality, and compliance

1. Screening devices do not detect every adulterant, pathogen, veterinary-drug residue, or contaminant. Use validated methods and competent laboratories for confirmatory testing as required.
2. AI outputs are decision support only. A trained, authorized human remains responsible for milk acceptance, segregation, release, payment disputes, and corrective actions.
3. Do not use an AI model to diagnose or prescribe treatment for animals. Veterinary decisions belong to qualified veterinary professionals.
4. Maintain calibration records, sample identity, chain of custody, cleaning records, temperature history, and audit logs.
5. Confirm applicable FSSAI requirements, local permissions, electrical/fire requirements, environmental requirements, and any scheme eligibility with the relevant authorities and qualified professionals.

## Development roadmap

- [x] Add initial local Streamlit + SQLite MVP scaffold
- [ ] Run and validate the application in the target Windows environment
- [ ] Add authentication, roles, and audit logs before multi-user deployment
- [ ] Add offline synchronization and backup/restore workflow
- [x] Add manual cooler temperature logs, equipment maintenance, cleaning records, and collection-to-batch allocation
- [ ] Integrate validated cooler telemetry and alert delivery
- [ ] Confirm site, operating model, stakeholders, and applicable compliance requirements
- [ ] Confirm cooler, analyser, weighing, and power-system specifications with vendors
- [ ] Pilot with controlled data and trained operators
- [ ] Validate reliability, security, usability, and operational economics
- [ ] Introduce AI analytics only after sufficient quality data and human review procedures exist

## Contributing

For now, contributions should focus on documentation, requirements clarification, test cases, and modular software components. Do not submit real farmer personal data, payment credentials, passwords, API keys, or identifiable animal-owner records.

## Project links

- HoneyVig AI/ML blog: https://ai-ml-honeyvig.blogspot.com/
- Support HoneyVig via Razorpay: https://razorpay.me/@honeyvig?amount=LaORF0cOqXzXsYKdgu1fsg%3D%3D

The article in this repository is a project draft. The blog link above points to the blog homepage, not to a claimed published article about this project.
