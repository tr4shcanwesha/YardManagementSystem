# YardFlow Yard Management

A Streamlit yard-management dashboard with connected vehicle-entry, queue,
parking, gate-exit, history, and analytics screens backed by session-scoped
mock data.

## Run

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Screens and workflow

- **Overview** — live queue, yard occupancy, detention alerts, recent activity,
  and operational KPIs.
- **Vehicle Entry** — register an arriving vehicle into the queue.
- **Queue Management** — filter arrivals and assign one to an available yard slot.
- **Parking Yard** — inspect zones A–C and reassign occupied slots.
- **Gate Exit** — complete a trip, record its turnaround, and free the slot.
- **Vehicle History** — search completed trips.
- **Analytics** — view vehicle distribution and seven-day departures.

All screens use the same mock records in Streamlit session state. Changes made
during a session flow through the overview, yard map, history, and analytics;
restarting the app restores the sample data.

## Code layout

- `app.py` — app setup, shared session state, and screen routing
- `data.py` — mock records, slot definitions, and icons
- `styles.py` — dashboard and workflow styling
- `components.py` — reusable HTML, escaping, and status helpers
- `sections.py` — screen renderers and vehicle workflow actions
