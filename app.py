"""YardFlow dashboard and vehicle-management workflows using mock data.

Run with: streamlit run app.py
"""

import streamlit as st

from data import create_mock_activity, create_mock_vehicles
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
    if "activity" not in st.session_state:
        st.session_state["activity"] = create_mock_activity()

    st.markdown(CSS, unsafe_allow_html=True)
    page = render_sidebar()
    render_header(page)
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
