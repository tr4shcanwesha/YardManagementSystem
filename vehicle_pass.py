"""Vehicle pass data and QR generation."""

import base64
import json
from datetime import datetime
from html import escape as escape_html
from io import BytesIO
from typing import TypedDict

import qrcode

from data import Vehicle


class VehiclePassAnalysis(TypedDict):
    dwell_minutes: int
    dwell_duration: str
    assessment: str
    summary: str


class VehiclePass(TypedDict):
    pass_id: str
    vehicle_number: str
    carrier: str
    goods: str
    arrival_time: str
    arrival_time_local: str
    status: str
    location: str
    parking_slot: str | None
    analysis: VehiclePassAnalysis


def build_vehicle_pass(
    vehicle: Vehicle,
    as_of: datetime | None = None,
) -> VehiclePass:
    entry_time = datetime.fromisoformat(vehicle["entry_time"])
    if vehicle["location"] == "exited":
        dwell_minutes = vehicle["turnaround_minutes"]
    else:
        current_time = as_of or datetime.now()
        elapsed_minutes = int((current_time - entry_time).total_seconds() // 60)
        dwell_minutes = max(vehicle["dwell_minutes"], elapsed_minutes)

    if vehicle["location"] == "yard":
        if dwell_minutes > 180:
            assessment = "Overdue"
            summary = "Vehicle has exceeded the 3-hour yard detention threshold."
        elif dwell_minutes >= 150:
            assessment = "Detention risk"
            summary = "Vehicle is approaching the 3-hour yard detention threshold."
        else:
            assessment = "Within limits"
            summary = "Vehicle is within the yard detention threshold."
    elif vehicle["location"] == "queue":
        assessment = "Long queue wait" if dwell_minutes > 30 else "Normal queue wait"
        summary = (
            "Vehicle has been waiting in the queue for over 30 minutes."
            if dwell_minutes > 30
            else "Vehicle is waiting in the entry queue."
        )
    else:
        assessment = "Trip completed"
        summary = "Vehicle has exited the yard."

    return {
        "pass_id": vehicle["pass_id"],
        "vehicle_number": vehicle["vehicle"],
        "carrier": vehicle["carrier"],
        "goods": vehicle["goods"],
        "arrival_time": vehicle["entry_time"],
        "arrival_time_local": entry_time.strftime("%d %b %Y, %I:%M %p"),
        "status": vehicle["status"],
        "location": vehicle["location"],
        "parking_slot": vehicle["slot"] or None,
        "analysis": {
            "dwell_minutes": dwell_minutes,
            "dwell_duration": _format_duration(dwell_minutes),
            "assessment": assessment,
            "summary": summary,
        },
    }


def generate_vehicle_pass_qr(pass_data: VehiclePass) -> bytes:
    payload = json.dumps(pass_data, ensure_ascii=False, separators=(",", ":"))
    image = qrcode.make(payload, error_correction=qrcode.constants.ERROR_CORRECT_L)
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def generate_printable_vehicle_pass(
    pass_data: VehiclePass,
    qr_image: bytes,
) -> str:
    analysis = pass_data["analysis"]
    qr_data = base64.b64encode(qr_image).decode("ascii")
    parking_slot = pass_data["parking_slot"] or "Not assigned"
    details = (
        ("Vehicle number", pass_data["vehicle_number"]),
        ("Carrier", pass_data["carrier"]),
        ("Goods / cargo", pass_data["goods"]),
        ("Arrival time", pass_data["arrival_time_local"]),
        ("Status", pass_data["status"]),
        ("Location", pass_data["location"]),
        ("Parking slot", parking_slot),
        ("Time on site", analysis["dwell_duration"]),
        ("Assessment", analysis["assessment"]),
        ("Analysis", analysis["summary"]),
    )
    rows = "".join(
        f"<tr><th>{escape_html(label)}</th><td>{escape_html(value)}</td></tr>"
        for label, value in details
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vehicle entry pass {escape_html(pass_data["pass_id"])}</title>
<style>
body{{font:16px Arial,sans-serif;color:#1d2428;margin:32px}}
main{{max-width:760px;margin:auto;border:1px solid #d8d8d1;border-radius:12px;padding:24px}}
h1{{margin:0 0 6px;color:#1f4d36}}.pass-id{{color:#6a7076;margin:0 0 20px}}
.content{{display:flex;align-items:flex-start;gap:24px}}
table{{border-collapse:collapse;flex:1}}th,td{{padding:9px 10px;border-bottom:1px solid #e5e5e0;text-align:left}}
th{{width:140px;color:#6a7076}}img{{width:190px;height:190px}}
@media print{{body{{margin:0}}main{{border:0}}}}
</style>
</head>
<body>
<main>
<h1>Vehicle entry pass</h1>
<p class="pass-id">Pass ID: {escape_html(pass_data["pass_id"])}</p>
<div class="content">
<table>{rows}</table>
<img src="data:image/png;base64,{qr_data}" alt="QR code with vehicle pass details">
</div>
</main>
</body>
</html>"""


def _format_duration(minutes: int) -> str:
    hours, remainder = divmod(minutes, 60)
    if hours:
        return f"{hours}h {remainder:02d}m"
    return f"{remainder}m"
