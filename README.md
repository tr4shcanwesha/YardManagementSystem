# YardFlow Yard Management

A Streamlit yard-management dashboard with connected vehicle-entry, queue,
parking, gate-exit, history, and analytics screens. New vehicle entries are
saved to Supabase; sample operational data remains session-scoped mock data.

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

## Supabase setup

1. Run `supabase_schema.sql` in the Supabase SQL Editor to create the tables,
   including the `vehicle_entries` table used by the app.
2. Set `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` in a project-root `.env`
   file or the application's server environment.
3. Keep the service-role key server-side and never commit it. The `.env` file
   is ignored by Git.

The app loads saved vehicle entries when it starts and writes a new entry to
Supabase before reporting registration success. If the database is unavailable,
the app displays the error and does not report the vehicle as saved. If the
table was just created, use **Retry database connection** or restart the app
after Supabase refreshes its schema cache.

## Screens and workflow

- **Overview** — live queue, yard occupancy, detention alerts, recent activity,
  and operational KPIs.
- **Vehicle Entry** — register an arriving vehicle with its goods, record the
  arrival time, and generate a printable entry pass with a downloadable QR
  code. Scanning the QR code reveals the visit details and a queue/detention
  assessment.
- **Queue Management** — filter arrivals and assign one to an available yard slot.
- **Parking Yard** — inspect zones A–C and reassign occupied slots.
- **Gate Exit** — complete a trip, record its turnaround, and free the slot.
- **Vehicle History** — search completed trips.
- **Analytics** — view vehicle distribution and seven-day departures.

Sample records and workflow changes remain in Streamlit session state.
Registered vehicle entries are also persisted in Supabase and loaded when the
app starts.

The QR pass contains a snapshot of its vehicle and visit details, so scanning
it does not require access to the running dashboard.

## Code layout

- `app.py` — app setup, shared session state, and screen routing
- `data.py` — vehicle types, mock records, slot definitions, and icons
- `database.py` — Supabase client and vehicle-entry persistence
- `styles.py` — dashboard and workflow styling
- `components.py` — reusable HTML, escaping, and status helpers
- `sections.py` — screen renderers and vehicle workflow actions
