"""YardFlow dashboard and vehicle-management workflows using mock data.

Run with: streamlit run app.py
"""

from uuid import uuid4

import streamlit as st

from data import create_mock_activity, create_mock_vehicles
from database import DatabaseError, load_vehicle_entries
from sections import (
    PAGE_COPY,
    render_analytics,
    render_gate_exit,
    render_header,
    render_overview,
    render_parking_yard,
    render_queue_management,
    render_sidebar,
    render_vehicle_entry,
    render_vehicle_history,
)
from styles import CSS


st.set_page_config(page_title="YardFlow", page_icon="🚛", layout="wide")


def main() -> None:
    if "vehicles" not in st.session_state:
        st.session_state["vehicles"] = create_mock_vehicles()
    for vehicle in st.session_state["vehicles"]:
        vehicle.setdefault("pass_id", uuid4().hex[:12].upper())
        vehicle.setdefault("goods", "General freight")
    if "activity" not in st.session_state:
        st.session_state["activity"] = create_mock_activity()
    if "database_vehicle_entries_loaded" not in st.session_state:
        try:
            saved_vehicles = load_vehicle_entries()
        except DatabaseError as error:
            st.session_state["database_load_error"] = str(error)
        else:
            known_pass_ids = {
                vehicle["pass_id"] for vehicle in st.session_state["vehicles"]
            }
            st.session_state["vehicles"].extend(
                vehicle
                for vehicle in saved_vehicles
                if vehicle["pass_id"] not in known_pass_ids
            )
            st.session_state["database_load_error"] = ""
        st.session_state["database_vehicle_entries_loaded"] = True

    st.markdown(CSS, unsafe_allow_html=True)
    page = render_sidebar()
    render_header(page)
    if st.session_state.get("database_load_error"):
        st.error(
            "Saved vehicle entries could not be loaded from Supabase: "
            + st.session_state["database_load_error"]
        )
        if st.button("Retry database connection", key="retry_database_connection"):
            st.session_state.pop("database_vehicle_entries_loaded", None)
            st.rerun()
    vehicles = st.session_state["vehicles"]
    activity = st.session_state["activity"]

    if page == "Overview":
        render_overview(vehicles, activity)
    elif page == "Vehicle Entry":
        render_vehicle_entry(vehicles, activity)
    elif page == "Queue Management":
        render_queue_management(vehicles, activity)
    elif page == "Parking Yard":
        render_parking_yard(vehicles, activity)
    elif page == "Gate Exit":
        render_gate_exit(vehicles, activity)
    elif page == "Vehicle History":
        render_vehicle_history(vehicles)
    elif page == "Analytics":
        render_analytics(vehicles)
    else:
        st.error(f"Unknown dashboard page: {PAGE_COPY.get(page, page)}")


main()
