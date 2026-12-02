"""Dashboard and workflow screen renderers."""

from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
from io import BytesIO
import re
from uuid import uuid4

import numpy as np
import streamlit as st
from PIL import Image, ImageEnhance, ImageOps

from components import duration, escaped, html, pill
from database import DatabaseError, save_vehicle_entry
from data import (
    Activity,
    BLOCKED_SLOTS,
    ICON,
    SLOT_IDS,
    Vehicle,
)
from vehicle_pass import (
    build_vehicle_pass,
    generate_printable_vehicle_pass,
    generate_vehicle_pass_qr,
)


PAGES = (
    "Overview",
    "Vehicle Entry",
    "Queue Management",
    "Parking Yard",
    "Gate Exit",
    "Vehicle History",
    "Analytics",
)

PAGE_COPY = {
    "Overview": "Monitor vehicle movement and yard operations.",
    "Vehicle Entry": "Register an arriving vehicle and add it to the queue.",
    "Queue Management": "Review arrivals and assign vehicles to an available yard slot.",
    "Parking Yard": "Inspect occupancy by zone and manage parking assignments.",
    "Gate Exit": "Complete a vehicle departure and release its parking slot.",
    "Vehicle History": "Search completed trips and review their turnaround times.",
    "Analytics": "Explore live yard utilization and recent vehicle departures.",
}

PLATE_PATTERN = re.compile(r"^([A-Z]{2})(\d{1,2})([A-Z]{1,3})(\d{4})$")
LETTER_POSITION_FIXES = str.maketrans({"0": "O", "1": "I", "8": "B", "5": "S"})
DIGIT_POSITION_FIXES = str.maketrans({"O": "0", "I": "1", "B": "8", "S": "5"})

NAV_ICONS = {
    "Overview": "grid",
    "Vehicle Entry": "truck",
    "Queue Management": "queue",
    "Parking Yard": "grid",
    "Gate Exit": "exit",
    "Vehicle History": "history",
    "Analytics": "chart",
}


@st.cache_resource(show_spinner=False)
def _get_ocr_reader():
    import easyocr

    return easyocr.Reader(["en"], gpu=False)


def _preprocess_plate_image(image_bytes: bytes) -> np.ndarray:
    with Image.open(BytesIO(image_bytes)) as source:
        grayscale = ImageOps.grayscale(ImageOps.exif_transpose(source))

    width, height = grayscale.size
    scale = min(3.0, 1800 / max(width, height))
    if scale != 1:
        grayscale = grayscale.resize(
            (round(width * scale), round(height * scale)),
            Image.Resampling.LANCZOS,
        )
    enhanced = ImageEnhance.Contrast(grayscale).enhance(1.8)
    return np.asarray(enhanced)


def _extract_plate(detections: list[tuple[str, float]]) -> tuple[str, float] | None:
    candidates: list[tuple[str, float]] = []
    texts = list(detections)
    if len(texts) > 1:
        texts.append((
            "".join(text for text, _ in detections),
            sum(confidence for _, confidence in detections) / len(detections),
        ))

    for text, confidence in texts:
        normalized = re.sub(r"[^A-Z0-9]", "", text.upper())
        for start in range(len(normalized)):
            found = False
            for length in range(min(11, len(normalized) - start), 7, -1):
                token = normalized[start:start + length]
                for district_length in (2, 1):
                    for series_length in (1, 2, 3):
                        if 2 + district_length + series_length + 4 != length:
                            continue
                        district_start = 2
                        series_start = district_start + district_length
                        digits_start = series_start + series_length
                        corrected = (
                            token[:2].translate(LETTER_POSITION_FIXES)
                            + token[district_start:series_start].translate(DIGIT_POSITION_FIXES)
                            + token[series_start:digits_start].translate(LETTER_POSITION_FIXES)
                            + token[digits_start:].translate(DIGIT_POSITION_FIXES)
                        )
                        match = PLATE_PATTERN.fullmatch(corrected)
                        if match:
                            state, district, series, number = match.groups()
                            plate = f"{state}{district} {series} {number}"
                            candidates.append((plate, confidence))
                            found = True
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                break

    return max(candidates, key=lambda item: item[1]) if candidates else None


def _read_plate(image_bytes: bytes) -> tuple[str, float] | None:
    image = _preprocess_plate_image(image_bytes)
    results = _get_ocr_reader().readtext(image, detail=1)
    return _extract_plate([
        (str(result[1]), float(result[2]))
        for result in results
    ])


def _reset_vehicle_photo() -> None:
    for key in (
        "vehicle_entry_plate_upload",
        "vehicle_entry_plate_camera",
        "vehicle_entry_photo_bytes",
        "vehicle_entry_photo_source",
        "vehicle_entry_ocr_upload_fingerprint",
        "vehicle_entry_ocr_camera_fingerprint",
        "vehicle_entry_ocr_status",
        "vehicle_entry_ocr_error",
        "vehicle_entry_ocr_source",
        "vehicle_entry_ocr_plate",
        "vehicle_entry_ocr_confidence",
        "vehicle_entry_pending_plate",
    ):
        st.session_state.pop(key, None)


def _navigate(page: str) -> None:
    st.session_state["active_page"] = page


def render_sidebar() -> str:
    with st.sidebar:
        html(f"""
        <div class="yf-brand"><div class="mark">{ICON["logo"]}</div><b>YardFlow</b></div>
        """)
        page = st.session_state.get("active_page", "Overview")
        for item in PAGES:
            icon_column, button_column = st.columns([0.22, 1], gap="small")
            with icon_column:
                html(f'<div class="yf-nav-icon">{ICON[NAV_ICONS[item]]}</div>')
            with button_column:
                st.button(
                    item,
                    key=f"nav_{item.lower().replace(' ', '_')}",
                    type="primary" if item == page else "secondary",
                    on_click=_navigate,
                    args=(item,),
                    use_container_width=True,
                )
        html('<div class="yf-sidebar-spacer"></div>')
        html("""
        <div class="yf-side-status"><span class="dot"></span>Yard System Online</div>
        """)
    return page


def render_header(page: str) -> None:
    today = datetime.now().strftime("%a, %d %b %Y")
    html(f"""
    <div class="yf-head">
      <div><h1>{escaped(page)}</h1><p>{escaped(PAGE_COPY[page])}</p></div>
      <div class="yf-right"><span>{today}</span><span class="live"><span class="dot"></span>Live Operations</span></div>
    </div>
    """)


def _record_activity(activity: list[Activity], text: str, kind: str) -> None:
    activity.insert(0, {
        "time": datetime.now().strftime("%I:%M %p"),
        "text": text,
        "kind": kind,
    })
    del activity[12:]


def _active_dwell(vehicle: Vehicle) -> int:
    elapsed = datetime.now() - datetime.fromisoformat(vehicle["entry_time"])
    return max(vehicle["dwell_minutes"], int(elapsed.total_seconds() // 60))


def _available_slots(vehicles: list[Vehicle]) -> list[str]:
    occupied = {vehicle["slot"] for vehicle in vehicles if vehicle["location"] == "yard"}
    return [
        slot for slot in SLOT_IDS
        if slot not in occupied and slot not in BLOCKED_SLOTS
    ]


def _table(headers: list[str], rows: list[list[str]], empty_message: str) -> None:
    if not rows:
        html(f'<div class="empty">{escaped(empty_message)}</div>')
        return
    header_html = "".join(f"<th>{escaped(header)}</th>" for header in headers)
    numeric_headers = {"Position", "Dwell", "Turnaround"}
    body_html = "".join(
        "<tr>" + "".join(
            f'<td class="numeric">{value}</td>' if header in numeric_headers
            else f"<td>{value}</td>"
            for header, value in zip(headers, row)
        ) + "</tr>"
        for row in rows
    )
    html(
        f'<div class="yf-table-wrap"><table class="yf"><thead><tr>{header_html}</tr></thead>'
        f'<tbody>{body_html}</tbody></table></div>'
    )


def _queue_rows(queue: list[Vehicle], limit: int | None = None) -> list[list[str]]:
    visible = queue[:limit] if limit is not None else queue
    return [
        [
            f'<span class="veh">{escaped(vehicle["vehicle"])}</span>',
            escaped(vehicle["carrier"]),
            escaped(vehicle["arrival"]),
            f'<span class="pos">{index:02d}</span>',
            pill(vehicle["status"]),
            duration(_active_dwell(vehicle)),
        ]
        for index, vehicle in enumerate(visible, start=1)
    ]


def _render_queue_table(queue: list[Vehicle], limit: int | None = None) -> None:
    _table(
        ["Vehicle", "Carrier", "Arrival", "Position", "Status", "Dwell"],
        _queue_rows(queue, limit),
        "No vehicles are currently in the queue.",
    )


def _render_kpis(vehicles: list[Vehicle]) -> None:
    inside = [vehicle for vehicle in vehicles if vehicle["location"] == "yard"]
    queue = [vehicle for vehicle in vehicles if vehicle["location"] == "queue"]
    exited = [vehicle for vehicle in vehicles if vehicle["location"] == "exited"]
    available = len(_available_slots(vehicles))
    avg_turnaround = (
        round(sum(vehicle["turnaround_minutes"] for vehicle in exited) / len(exited))
        if exited else 0
    )
    risk_count = sum(_active_dwell(vehicle) >= 150 for vehicle in inside)
    overdue_count = sum(_active_dwell(vehicle) > 180 for vehicle in inside)
    waiting_over_30 = sum(_active_dwell(vehicle) > 30 for vehicle in queue)
    kpis = [
        ("Vehicles Inside", str(len(inside)), "", "Currently in the yard", "truck", "var(--green)"),
        ("Vehicles in Queue", str(len(queue)), "", f"{waiting_over_30} waiting over 30m", "queue", "var(--amber)"),
        ("Available Slots", str(available), " / 36", f"{round(len(inside) / len(SLOT_IDS) * 100)}% occupied", "grid", "var(--green)"),
        ("Avg. Turnaround", duration(avg_turnaround), "", "Based on completed trips", "clock", "var(--green)"),
        ("Detention Risk", str(risk_count), " vehicles", f"{overdue_count} overdue · {risk_count - overdue_count} near limit", "alert", "var(--red)"),
    ]
    for column, (label, value, unit, sub, icon, tone) in zip(st.columns(5), kpis):
        with column:
            html(f"""
            <div class="kpi" style="--tone:{tone}">
              <div class="top"><span>{label}</span><span class="ic">{ICON[icon]}</span></div>
              <div class="val">{escaped(value)}<small>{escaped(unit)}</small></div>
              <div class="sub">{escaped(sub)}</div>
            </div>
            """)


def render_occupancy(
    vehicles: list[Vehicle],
    compact: bool = False,
    zone: str = "A",
) -> None:
    inside = [vehicle for vehicle in vehicles if vehicle["location"] == "yard"]
    vehicle_by_slot = {vehicle["slot"]: vehicle for vehicle in inside}
    available = _available_slots(vehicles)
    occupied_count = len(inside)
    percent = round(occupied_count / len(SLOT_IDS) * 100)
    slot_ids = SLOT_IDS[:12] if compact else [
        slot for slot in SLOT_IDS if slot.startswith(zone)
    ]
    cells = []
    for slot in slot_ids:
        vehicle = vehicle_by_slot.get(slot)
        if slot in BLOCKED_SLOTS:
            state, label = "b", "Blocked"
        elif vehicle:
            state, label = "o", vehicle["vehicle"]
        else:
            state, label = "a", "Free"
        cells.append(
            f'<div class="slot {state}">{escaped(slot)}<em>{escaped(label)}</em></div>'
        )
    row_groups = [
        f'<div class="row">{"".join(cells[index:index + 6])}</div>'
        for index in range(0, len(cells), 6)
    ]
    rows = '<div class="drive-lane"><span>DRIVE AISLE</span></div>'.join(row_groups)
    title = "Yard Occupancy" if compact else f"Zone {escaped(zone)}"
    with st.container(border=True):
        html(f"""
        <div class="card-h"><h3>{title}</h3><span class="lnk">36 total slots</span></div>
        <div class="occ-n">{occupied_count} <small>/ {len(SLOT_IDS)} slots occupied</small></div>
        <div class="bar"><i style="width:{percent}%"></i></div>
        <div class="occ-meta"><span>{percent}% occupancy</span><span>{len(available)} available</span></div>
        <div class="yard">{rows}</div>
        <div class="legend">
          <span><i style="background:#b7d5c2"></i>Available</span>
          <span><i style="background:#e6cd8f"></i>Occupied</span>
          <span><i style="background:#c5c1b5"></i>Blocked</span>
        </div>
        """)


def _render_activity(activity: list[Activity]) -> None:
    icon_for = {
        "slot": ICON["grid"],
        "enter": ICON["truck"],
        "queue": ICON["queue"],
        "doc": ICON["history"],
        "exit": ICON["exit"],
    }
    items = "".join(
        f'<div class="tl-i"><div class="tl-ic">{icon_for.get(item["kind"], ICON["history"])}</div>'
        f'<div class="tl-t">{escaped(item["text"])}<small>{escaped(item["time"])}</small></div></div>'
        for item in activity[:5]
    )
    with st.container(border=True):
        html(f'<div class="card-h"><h3>Recent Activity</h3></div><div class="tl">{items}</div>')


def _render_alerts(vehicles: list[Vehicle]) -> None:
    at_risk = [
        vehicle for vehicle in vehicles
        if vehicle["location"] == "yard" and _active_dwell(vehicle) >= 150
    ]
    alerts = []
    for vehicle in sorted(at_risk, key=_active_dwell, reverse=True):
        dwell = _active_dwell(vehicle)
        overdue = dwell > 180
        threshold_label = (
            f"Overdue · {duration(dwell - 180)} over"
            if overdue else f"Approaching · {duration(180 - dwell)} left"
        )
        level = "red" if overdue else "amber"
        alerts.append(
            f'<div class="al {level}"><div><b>{escaped(vehicle["vehicle"])}</b>'
            f'<div class="meta">Dwell {duration(dwell)}</div></div>'
            f'<div class="r"><span class="st">{escaped(threshold_label)}</span></div></div>'
        )
    if not alerts:
        alerts.append('<div class="empty">No vehicles are approaching the detention threshold.</div>')
    with st.container(border=True):
        html(
            '<div class="card-h"><h3>Detention Alerts</h3>'
            '<span class="lnk" style="color:var(--muted)">Threshold 3h</span></div>'
            + "".join(alerts)
        )


def render_overview(vehicles: list[Vehicle], activity: list[Activity]) -> None:
    _render_kpis(vehicles)
    left, right = st.columns([1.75, 1], gap="medium")
    with left:
        with st.container(border=True):
            html('<div class="card-h"><h3>Vehicle Queue</h3></div>')
            queue = [vehicle for vehicle in vehicles if vehicle["location"] == "queue"]
            _render_queue_table(queue, limit=5)
            st.button(
                "Open Queue Management",
                key="overview_queue_link",
                on_click=_navigate,
                args=("Queue Management",),
            )
    with right:
        render_occupancy(vehicles, compact=True)

    activity_column, alert_column = st.columns(2, gap="medium")
    with activity_column:
        _render_activity(activity)
    with alert_column:
        _render_alerts(vehicles)


def render_vehicle_entry(vehicles: list[Vehicle], activity: list[Activity]) -> None:
    st.subheader("New vehicle arrival")
    st.write("Register the vehicle to add it to the live queue.")

    if st.session_state.pop("vehicle_entry_clear_form_on_next_run", False):
        st.session_state["vehicle_entry_vehicle_number"] = ""
        st.session_state["vehicle_entry_carrier"] = ""
        st.session_state["vehicle_entry_goods"] = ""
    if st.session_state.pop("vehicle_entry_clear_photo_on_next_run", False):
        _reset_vehicle_photo()

    upload_column, registration_column = st.columns(2, gap="medium")
    with upload_column:
        with st.container(border=True):
            html('<div class="card-h"><h3>Upload a plate photo</h3></div>')

            if "vehicle_entry_photo_bytes" not in st.session_state:
                uploaded_image = st.file_uploader(
                    "Choose a JPG or PNG image",
                    type=["jpg", "jpeg", "png"],
                    key="vehicle_entry_plate_upload",
                )
                html('<div class="yf-or-capture">or capture</div>')
                camera_image = st.camera_input(
                    "Take a plate photo",
                    key="vehicle_entry_plate_camera",
                )

                selected_image = camera_image or uploaded_image
                if selected_image is not None:
                    image_bytes = selected_image.getvalue()
                    source = "camera" if camera_image is not None else "upload"
                    st.session_state["vehicle_entry_photo_bytes"] = image_bytes
                    st.session_state["vehicle_entry_photo_source"] = source
                    fingerprint = sha256(image_bytes).hexdigest()
                    fingerprint_key = f"vehicle_entry_ocr_{source}_fingerprint"
                    if st.session_state.get(fingerprint_key) != fingerprint:
                        st.session_state[fingerprint_key] = fingerprint
                        st.session_state["vehicle_entry_ocr_source"] = source
                        with st.spinner("Reading the vehicle number…"):
                            try:
                                detection = _read_plate(image_bytes)
                            except (ImportError, OSError, RuntimeError, ValueError) as error:
                                st.session_state["vehicle_entry_ocr_status"] = "error"
                                st.session_state["vehicle_entry_ocr_error"] = str(error)
                            else:
                                if detection is None:
                                    st.session_state["vehicle_entry_ocr_status"] = "not_found"
                                    st.session_state["vehicle_entry_ocr_confidence"] = 0.0
                                else:
                                    plate, confidence = detection
                                    confidence = max(0.0, min(1.0, confidence))
                                    st.session_state["vehicle_entry_ocr_status"] = "detected"
                                    st.session_state["vehicle_entry_ocr_plate"] = plate
                                    st.session_state["vehicle_entry_ocr_confidence"] = confidence
                                    st.session_state["vehicle_entry_pending_plate"] = plate
                        st.rerun()

            photo_bytes = st.session_state.get("vehicle_entry_photo_bytes")
            if photo_bytes is not None:
                st.image(photo_bytes, caption="Plate photo", width="stretch")
                st.button(
                    "Retake",
                    key="vehicle_entry_retake_photo",
                    on_click=_reset_vehicle_photo,
                    type="secondary",
                )

            ocr_status = st.session_state.get("vehicle_entry_ocr_status")
            if photo_bytes is not None and ocr_status == "detected":
                confidence = st.session_state["vehicle_entry_ocr_confidence"]
                st.caption(
                    "Vehicle number filled in registration: "
                    f'{st.session_state["vehicle_entry_ocr_plate"]}'
                )
                st.progress(confidence, text=f"OCR confidence · {confidence:.0%}")
            elif photo_bytes is not None and ocr_status == "not_found":
                st.warning("No plate detected. Retake the photo or type the number.")
            elif photo_bytes is not None and ocr_status == "error":
                st.error(
                    "OCR could not process the photo: "
                    + st.session_state["vehicle_entry_ocr_error"]
                )

    with registration_column:
        with st.container(border=True):
            html('<div class="card-h"><h3>Vehicle registration</h3></div>')
            detected_plate = st.session_state.pop("vehicle_entry_pending_plate", None)
            if detected_plate:
                st.session_state["vehicle_entry_vehicle_number"] = detected_plate
            with st.form("vehicle_entry_form", clear_on_submit=True):
                vehicle_number = st.text_input(
                    "Vehicle number (required)",
                    placeholder="TS09 AB 4821",
                    key="vehicle_entry_vehicle_number",
                )
                carrier = st.text_input(
                    "Carrier (required)",
                    placeholder="e.g. BlueDart Logistics",
                    key="vehicle_entry_carrier",
                )
                goods = st.text_input(
                    "Goods / cargo (required)",
                    placeholder="e.g. Packaged electronics",
                    max_chars=140,
                    key="vehicle_entry_goods",
                )
                submitted = st.form_submit_button(
                    "Register",
                    use_container_width=True,
                )

            if submitted:
                compact_number = re.sub(r"[^A-Z0-9]", "", vehicle_number.upper())
                match = PLATE_PATTERN.fullmatch(compact_number)
                if not match:
                    st.error("Enter a valid Indian vehicle number, for example TS09 AB 4821.")
                elif not carrier.strip():
                    st.error("Enter the carrier name.")
                elif not goods.strip():
                    st.error("Enter a goods / cargo description.")
                else:
                    state, district, series, number = match.groups()
                    normalized_number = f"{state}{district} {series} {number}"
                    duplicate_inside = any(
                        record["location"] == "yard"
                        and re.sub(r"[^A-Z0-9]", "", record["vehicle"].upper())
                        == compact_number
                        for record in vehicles
                    )
                    if duplicate_inside:
                        st.error("This vehicle is already inside the yard.")
                    else:
                        now = datetime.now().replace(second=0, microsecond=0)
                        new_vehicle: Vehicle = {
                            "pass_id": uuid4().hex[:12].upper(),
                            "vehicle": normalized_number,
                            "carrier": carrier.strip(),
                            "goods": goods.strip(),
                            "arrival": now.strftime("%I:%M %p"),
                            "entry_time": now.isoformat(),
                            "exit_time": "",
                            "status": "Waiting",
                            "location": "queue",
                            "slot": "",
                            "dwell_minutes": 0,
                            "turnaround_minutes": 0,
                        }
                        try:
                            save_vehicle_entry(new_vehicle)
                        except DatabaseError as error:
                            st.error(f"Vehicle entry was not saved: {error}")
                        else:
                            st.session_state["database_load_error"] = ""
                            vehicles.append(new_vehicle)
                            st.session_state["generated_vehicle_pass_id"] = new_vehicle["pass_id"]
                            _record_activity(
                                activity,
                                f"{normalized_number} registered at vehicle entry",
                                "enter",
                            )
                            st.session_state["vehicle_entry_clear_form_on_next_run"] = True
                            st.session_state["vehicle_entry_clear_photo_on_next_run"] = True
                            st.toast(f"{normalized_number} registered successfully.", icon="✅")
                            st.rerun()

    generated_pass_id = st.session_state.get("generated_vehicle_pass_id")
    generated_vehicle = next(
        (vehicle for vehicle in vehicles if vehicle["pass_id"] == generated_pass_id),
        None,
    )
    if generated_vehicle is not None:
        pass_data = build_vehicle_pass(generated_vehicle)
        qr_code = generate_vehicle_pass_qr(pass_data)
        with st.container(border=True):
            st.subheader("Vehicle entry pass")
            st.caption("Scan the QR code to read the complete visit details and vehicle analysis.")
            details_column, qr_column = st.columns([2, 1], gap="medium")
            with details_column:
                st.markdown(f"**Pass ID:** {pass_data['pass_id']}")
                st.markdown(f"**Vehicle number:** {pass_data['vehicle_number']}")
                st.markdown(f"**Carrier:** {pass_data['carrier']}")
                st.markdown(f"**Goods / cargo:** {pass_data['goods']}")
                st.markdown(f"**Arrival time:** {pass_data['arrival_time_local']}")
                st.markdown(f"**Status:** {pass_data['status']}")
                analysis = pass_data["analysis"]
                st.metric("Time on site", analysis["dwell_duration"])
                st.info(f"{analysis['assessment']} — {analysis['summary']}")
            with qr_column:
                st.image(qr_code, caption="Scan for pass details and analysis", width=220)
                st.download_button(
                    "Download printable pass",
                    data=generate_printable_vehicle_pass(pass_data, qr_code),
                    file_name=f"vehicle-pass-{pass_data['pass_id']}.html",
                    mime="text/html",
                    key=f"download_printable_pass_{pass_data['pass_id']}",
                )
                st.download_button(
                    "Download QR code",
                    data=qr_code,
                    file_name=f"vehicle-pass-{pass_data['pass_id']}.png",
                    mime="image/png",
                    key=f"download_vehicle_pass_{pass_data['pass_id']}",
                )

    st.subheader("Queue snapshot")
    queue = [vehicle for vehicle in vehicles if vehicle["location"] == "queue"]
    _render_queue_table(queue)


def render_queue_management(
    vehicles: list[Vehicle],
    activity: list[Activity],
) -> None:
    queue = [vehicle for vehicle in vehicles if vehicle["location"] == "queue"]
    with st.container(border=True):
        left, right = st.columns([2, 1])
        query = left.text_input("Search queue", placeholder="Vehicle number or carrier", key="queue_search")
        statuses = ["All statuses"] + sorted({vehicle["status"] for vehicle in queue})
        status = right.selectbox("Filter by status", statuses, key="queue_status_filter")
        filtered = [
            vehicle for vehicle in queue
            if (not query or query.casefold() in vehicle["vehicle"].casefold()
                or query.casefold() in vehicle["carrier"].casefold())
            and (status == "All statuses" or vehicle["status"] == status)
        ]
        _render_queue_table(filtered)

    available = _available_slots(vehicles)
    if not queue:
        st.info("The queue is empty. Register a vehicle from Vehicle Entry.")
    elif not available:
        st.warning("There are no available parking slots. Complete a gate exit before assigning another vehicle.")
    else:
        st.subheader("Assign a vehicle to the yard")
        with st.form("queue_assignment_form"):
            selected_number = st.selectbox(
                "Vehicle to assign",
                [vehicle["vehicle"] for vehicle in queue],
            )
            selected_slot = st.selectbox("Available parking slot", available)
            submitted = st.form_submit_button("Assign slot and move to yard")
        if submitted:
            selected = next(vehicle for vehicle in queue if vehicle["vehicle"] == selected_number)
            selected["location"] = "yard"
            selected["status"] = "Inside"
            selected["slot"] = selected_slot
            selected["dwell_minutes"] = _active_dwell(selected)
            _record_activity(activity, f"{selected_number} assigned to slot {selected_slot}", "slot")
            st.success(f"{selected_number} moved to slot {selected_slot}.")


def render_parking_yard(
    vehicles: list[Vehicle],
    activity: list[Activity],
) -> None:
    occupied = [vehicle for vehicle in vehicles if vehicle["location"] == "yard"]
    zone = st.selectbox("Parking zone", ["A", "B", "C"], key="parking_zone")
    render_occupancy(vehicles, zone=zone)
    st.subheader("Vehicles currently parked")
    _table(
        ["Vehicle", "Carrier", "Slot", "Dwell"],
        [
            [
                f'<span class="veh">{escaped(vehicle["vehicle"])}</span>',
                escaped(vehicle["carrier"]),
                f'<span class="pos">{escaped(vehicle["slot"])}</span>',
                duration(_active_dwell(vehicle)),
            ]
            for vehicle in occupied
        ],
        "No vehicles are currently parked in the yard.",
    )

    available = _available_slots(vehicles)
    if occupied and available:
        st.subheader("Reassign a parking slot")
        with st.form("slot_reassignment_form"):
            selected_number = st.selectbox(
                "Vehicle to reassign",
                [vehicle["vehicle"] for vehicle in occupied],
            )
            new_slot = st.selectbox("New available slot", available)
            submitted = st.form_submit_button("Reassign slot")
        if submitted:
            selected = next(vehicle for vehicle in occupied if vehicle["vehicle"] == selected_number)
            old_slot = selected["slot"]
            selected["slot"] = new_slot
            _record_activity(
                activity,
                f"{selected_number} moved from slot {old_slot} to {new_slot}",
                "slot",
            )
            st.success(f"{selected_number} is now assigned to slot {new_slot}.")


def render_gate_exit(vehicles: list[Vehicle], activity: list[Activity]) -> None:
    inside = [vehicle for vehicle in vehicles if vehicle["location"] == "yard"]
    st.subheader("Process a vehicle departure")
    if not inside:
        st.info("There are no vehicles waiting to exit.")
        return

    with st.form("gate_exit_form"):
        selected_number = st.selectbox(
            "Vehicle at the exit gate",
            [vehicle["vehicle"] for vehicle in inside],
        )
        submitted = st.form_submit_button("Confirm gate exit")
    if submitted:
        selected = next(vehicle for vehicle in inside if vehicle["vehicle"] == selected_number)
        exited = datetime.now().replace(second=0, microsecond=0)
        selected["dwell_minutes"] = _active_dwell(selected)
        selected["turnaround_minutes"] = selected["dwell_minutes"]
        selected["exit_time"] = exited.isoformat()
        selected["location"] = "exited"
        selected["status"] = "Exited"
        old_slot = selected["slot"]
        selected["slot"] = ""
        _record_activity(
            activity,
            f"{selected_number} exited the yard and released slot {old_slot}",
            "exit",
        )
        st.success(f"{selected_number} exited successfully. Slot {old_slot} is available again.")

    st.subheader("Vehicles inside")
    _table(
        ["Vehicle", "Carrier", "Slot", "Dwell"],
        [
            [
                f'<span class="veh">{escaped(vehicle["vehicle"])}</span>',
                escaped(vehicle["carrier"]),
                f'<span class="pos">{escaped(vehicle["slot"])}</span>',
                duration(_active_dwell(vehicle)),
            ]
            for vehicle in inside
        ],
        "No vehicles are currently inside the yard.",
    )


def render_vehicle_history(vehicles: list[Vehicle]) -> None:
    history = [vehicle for vehicle in vehicles if vehicle["location"] == "exited"]
    query = st.text_input(
        "Search vehicle history",
        placeholder="Search by vehicle or carrier",
        key="history_search",
    )
    filtered = [
        vehicle for vehicle in history
        if not query
        or query.casefold() in vehicle["vehicle"].casefold()
        or query.casefold() in vehicle["carrier"].casefold()
    ]
    filtered.sort(key=lambda vehicle: vehicle["exit_time"], reverse=True)
    _table(
        ["Vehicle", "Carrier", "Arrival", "Exit time", "Turnaround"],
        [
            [
                f'<span class="veh">{escaped(vehicle["vehicle"])}</span>',
                escaped(vehicle["carrier"]),
                escaped(vehicle["arrival"]),
                escaped(datetime.fromisoformat(vehicle["exit_time"]).strftime("%d %b %Y, %I:%M %p")),
                duration(vehicle["turnaround_minutes"]),
            ]
            for vehicle in filtered
        ],
        "No completed trips match this search.",
    )
    st.caption(f"Showing {len(filtered)} of {len(history)} completed trips.")


def render_analytics(vehicles: list[Vehicle]) -> None:
    queue = [vehicle for vehicle in vehicles if vehicle["location"] == "queue"]
    inside = [vehicle for vehicle in vehicles if vehicle["location"] == "yard"]
    exited = [vehicle for vehicle in vehicles if vehicle["location"] == "exited"]
    average = (
        round(sum(vehicle["turnaround_minutes"] for vehicle in exited) / len(exited))
        if exited else 0
    )
    metric_columns = st.columns(4)
    metrics = [
        ("Queue", len(queue)),
        ("Vehicles inside", len(inside)),
        ("Completed trips", len(exited)),
        ("Avg. turnaround", duration(average)),
    ]
    for column, (label, value) in zip(metric_columns, metrics):
        column.metric(label, value)

    st.subheader("Current vehicle distribution")
    st.bar_chart({
        "Vehicles": {
            "Queue": len(queue),
            "Inside yard": len(inside),
            "Completed": len(exited),
        }
    })

    departures: Counter[str] = Counter()
    today = datetime.now().date()
    for vehicle in exited:
        exit_date = datetime.fromisoformat(vehicle["exit_time"]).date()
        if today - timedelta(days=6) <= exit_date <= today:
            departures[exit_date.strftime("%d %b")] += 1
    last_seven_days = [
        (today - timedelta(days=offset)).strftime("%d %b")
        for offset in range(6, -1, -1)
    ]
    st.subheader("Completed trips · last 7 days")
    st.bar_chart({
        "Departures": {
            day: departures.get(day, 0)
            for day in last_seven_days
        }
    })
