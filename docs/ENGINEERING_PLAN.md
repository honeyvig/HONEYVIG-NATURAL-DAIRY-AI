# Preliminary Engineering Plan

## 1. Purpose and status

This document defines a concept-level engineering basis for a modular village dairy collection hub. The first planning case is 500 litres per day in Punjab, India. It is a feasibility and requirements document, not a construction drawing, process guarantee, or vendor specification.

A qualified dairy/process engineer, architect, electrical engineer, food-safety professional, and local authorities must review the final design.

## 2. Design basis

- Nominal daily intake: 500 L/day.
- Planning operation: 26 days/month.
- Indicative monthly throughput: 13,000 L/month if the hub consistently receives 500 L/day.
- Milk supply pattern, peak-hour arrival rate, species mix, fat/SNF payment model, collection routes, and dispatch schedule must be measured before final sizing.
- The cooler's usable capacity, pull-down performance, agitation, compressor duty, and backup-power needs must be confirmed with vendors against actual operating conditions.

## 3. Functional process flow

1. Supplier identity and delivery are recorded.
2. Milk is weighed using a verified scale.
3. Representative sample is collected using a documented hygienic procedure.
4. Required screening tests are performed using suitable, maintained instruments.
5. Authorized staff record acceptance, hold, rejection, or referral for confirmatory testing.
6. Accepted milk is assigned to a traceable batch and transferred through hygienic equipment.
7. Cooling and storage temperatures are monitored and logged.
8. Dispatch records link the batch to destination, vehicle, time, and quantity.
9. Payment calculations are generated from approved records and reconciled.
10. Cleaning, calibration, maintenance, and deviations are documented.

## 4. Facility concept

An indicative 48–60 m² facility may be explored, subject to site survey and local building requirements. Plan a one-way hygienic flow from reception and sampling through accepted-milk transfer, cooling, and dispatch. Separate staff hygiene, cleaning chemicals, waste, and rejected/held milk handling from clean product movement.

An illustrative 8 m × 6 m footprint is only a space-planning placeholder. Final dimensions and room separations must follow the process, equipment vendor drawings, drainage, ventilation, and applicable regulations.

## 5. Preliminary equipment schedule

| System | Preliminary concept | Verification required |
|---|---|---|
| Bulk milk cooling | Approximately 500 L SS304 bulk milk cooler | Cooling curve, insulation, agitator, compressor, cleaning, warranty, power draw |
| Weighing | Platform or milk-weighing system suitable for the receiving method | Capacity, accuracy, verification/legal metrology requirements |
| Milk analyser | Suitable routine composition analyser | Parameter list, repeatability, calibration, service, sample handling |
| Screening | Test kits/methods selected from the actual hazard plan | Method validation, limits, operator competency, confirmatory lab pathway |
| Temperature | Calibrated probes/data logger | Accuracy, placement, calibration interval, alarms |
| Transfer | Food-grade pump, hoses, valves, fittings | Hygienic design, cleanability, material certificates |
| Cleaning | Documented cleaning and sanitation system | Chemical compatibility, concentration, contact time, verification |
| IT | Android device, local network, optional printer | Offline operation, backup, access control |
| Power | Solar-assisted hybrid supply with backup | Load survey, motor starting current, phase, autonomy, earthing and protection |

Do not assume a single analyser or handheld device can identify all adulterants, pathogens, or residues. Build a risk-based test plan with qualified food-safety personnel and an appropriate laboratory.

## 6. Energy concept

An early concept considered approximately 3 kWp PV, a 5 kW hybrid inverter, 5 kWh LFP battery, and a provisional 7.5 kVA generator. These are **not final sizes**. A site energy audit must measure the cooler compressor, pumps, lighting, IT, and other loads, including motor starting current, duty cycle, phase, power factor, seasonal solar availability, and required backup duration.

The final design must include correctly rated overcurrent and residual-current protection, isolation, surge/lightning protection as applicable, earthing, cable sizing, battery protection, ventilation, safe generator changeover, and emergency shutdown. Electrical design and installation must be completed and tested by qualified personnel.

## 7. Preliminary cost planning

A previous concept-level planning envelope was approximately ₹10–15 lakh, with an illustrative allocation near ₹15 lakh:

| Cost head | Indicative amount |
|---|---:|
| Cooler | ₹2.80 lakh |
| Quality testing equipment | ₹1.05 lakh |
| Collection automation | ₹0.75 lakh |
| Solar PV | ₹1.55 lakh |
| Hybrid inverter | ₹0.65 lakh |
| Battery | ₹0.90 lakh |
| Generator | ₹1.45 lakh |
| Software development | ₹1.80 lakh |
| Site works | ₹1.40 lakh |
| Training | ₹0.35 lakh |
| Contingency | ₹1.30 lakh |
| Working capital | ₹1.00 lakh |
| **Illustrative total** | **₹15.00 lakh** |

These are rough planning allowances, not supplier quotations or current market prices. Taxes, freight, installation, civil changes, permits, financing, recurring service, calibration, laboratory tests, insurance, and working-capital needs may change the total. Obtain multiple written quotations.

## 8. Operating-cost illustration

At 500 L/day for 26 days, planned monthly volume is 13,000 L. An illustrative ₹45,000/month hub operating cost would equal about ₹3.46/L before capital depreciation, financing, procurement finance, and other excluded costs. This is a scenario calculation, not a verified cost forecast. Replace it with measured electricity/fuel, labour, testing, cleaning, maintenance, logistics, rent, and administrative costs.

## 9. Critical design decisions still open

- Milk source mix and peak-hour intake profile
- Collection and dispatch schedules
- Exact test panel and acceptance thresholds
- Cooler pull-down requirement and dispatch temperature
- Water availability, quality, drainage, and wastewater handling
- Grid connection, outage frequency, and generator fuel logistics
- Site dimensions, access, flood risk, and local permissions
- Payment formula and dispute process
- Data retention, consent, privacy, and connectivity
- Service availability and spare parts for selected equipment

## 10. Commissioning principle

Do not accept the facility based only on equipment delivery. Commission each subsystem against written vendor specifications, calibrated instruments, documented test records, operator training, emergency procedures, and the pilot acceptance checklist in this repository.
