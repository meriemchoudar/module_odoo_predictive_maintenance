# Predictive Maintenance (Odoo 17)

The `predictive_maintenance` module estimates the next failure of each machine from its corrective maintenance history, and lets the user plan a preventive request.

Team: Kherouf  Ikram,choudar Meriem,Mahiddine Marwa, Chamaine Loubna.
Major: MIMI

## Requirements

- Windows and Odoo 17 Community
- Odoo apps: Maintenance (required by the module), plus Sales and Inventory for the business scenario

## Installation

1. 1. Download the repository (Code > Download ZIP), extract it, rename
   the folder to `predictive_maintenance`, and copy it to
   `C:\odoo-custom-addons\`.
2. Check that `addons_path` in your `odoo.conf` includes Odoo’s `addons` folder and `C:\odoo-custom-addons`.
3. Restart Odoo, enable developer mode, then in Apps: “Update Apps List” and activate “Maintenance Prédictive”.

## Usage

1. Create the machines `Presse hydraulique` and `Tour CNC` in Maintenance.
2. Import the failure history `pannes.csv` into Maintenance Requests.
3. Open a machine, set “Seuil d’alerte (jours)” (default: 14) and click “Analyser et planifier”.
4. See the graph and pivot views in Maintenance > Reporting > “Analyses prédictives”.

A scheduled action refreshes the indicators every day. Preventive requests are created only when the button is clicked.

## Calculation

| Indicator | Rule |
|---|---|
| Failures | distinct dates of non-archived corrective requests |
| MTBF (days) | average gap between consecutive failure dates |
| Next failure | last failure date + rounded MTBF |
| Days left | next failure − today |
| Status | critical if days left ≤ threshold, otherwise normal |
| Validation error | average gap in days between each past failure (from the third) and its prediction from earlier ones |

With fewer than two dates, the status is “insufficient data”.

The preventive request is scheduled 3 days before the estimated failure (not before today). No new one is created if a preventive request is already open for the machine.

## Validation (with `pannes.csv`, on 25/12/2026)

| Machine | Failures | MTBF | Next failure | Days left | Status | Error |
|---|---|---|---|---|---|---|
| Presse hydraulique | 5 | 30 | 02/01/2027 | 8 | Critical | 2 days |
| Tour CNC | 3 | 76.5 | 15/02/2027 | 52 | Normal | 3 days |

## Processes

`predictive_maintenance.bpmn` shows the operational flow and the predictive maintenance flow.

## Analytics and automation

- Graph and pivot views: “Analyses prédictives” menu
  under Maintenance reporting.
- Automatic daily refresh of the indicators.
- Access rights on equipment.



