# MVP Software Validation Checklist

- [ ] Farmer creation and duplicate farmer-code rejection
- [ ] Collection entry with positive quantity and valid farmer
- [ ] Quality record linked to the correct collection and sample ID
- [ ] Batch creation and duplicate batch-code rejection
- [ ] Payment calculation reconciles to collection volume and approved rate
- [ ] CSV exports open correctly and match database records
- [ ] Database backup and restore tested
- [ ] Local-only access confirmed; no public exposure
- [ ] Operator workflow and data correction procedure documented

This software checklist does not replace equipment commissioning, food-safety validation, regulatory review, or laboratory testing.


## Milestone 2 validation cases

The following cases are added to the software test suite and should also be checked manually in the Streamlit interface:

- Save a cooler temperature reading with cooler ID, method, operator and review status; confirm it appears newest-first in the table and CSV export.
- Register equipment with a unique equipment code; confirm a duplicate code is rejected.
- Save preventive maintenance with a next-due date and downtime; confirm the equipment name/code appears in the maintenance history.
- Save a cleaning record with SOP, agent, concentration, contact time, performer and verifier; confirm the saved values remain visible.
- Allocate part of a collection to a batch; confirm the allocation is visible with source farmer and destination batch.
- Attempt to allocate more than the remaining source collection quantity; the operation must be rejected.
- Attempt to allocate more than the remaining destination batch capacity; the operation must be rejected.
- Allocate one collection across two batches and confirm the sum never exceeds the original collection quantity.
- Export cooler logs, equipment, maintenance, cleaning and batch allocation CSV files.

**Execution status:** These are planned/committed test cases. They have not been run in a Windows environment in this development session. Before pilot use, run `python -m pytest -q`, exercise each screen with synthetic data, and review the backup/restore process.
