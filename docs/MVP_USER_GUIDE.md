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
