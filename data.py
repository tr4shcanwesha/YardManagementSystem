"""Mock data and identifiers shared by YardFlow screens."""

from datetime import datetime, timedelta
from typing import TypedDict
from uuid import uuid4


class Vehicle(TypedDict):
    pass_id: str
    vehicle: str
    carrier: str
    goods: str
    arrival: str
    entry_time: str
    exit_time: str
    status: str
    location: str
    slot: str
    dwell_minutes: int
    turnaround_minutes: int


class Activity(TypedDict):
    time: str
    text: str
    kind: str


PILL = {
    "Waiting": ("#8a5a00", "#f7e8c4"),
    "Documents": ("#3d5468", "#e1e9ef"),
    "Slot Assigned": ("#1f5a3c", "#dcebe1"),
    "Loading": ("#ffffff", "#1f4d36"),
    "Inside": ("#1f5a3c", "#dcebe1"),
    "Exited": ("#3d5468", "#e1e9ef"),
}

SLOT_IDS = [f"{zone}{number:02d}" for zone in "ABC" for number in range(1, 13)]
BLOCKED_SLOTS = {"C11", "C12"}
OCCUPIED_SLOT_IDS = [
    "A01", "A02", "A04", "A06", "A09", "A10", "A12",
    "B01", "B03", "B04", "B06", "B08", "B09", "B11", "B12",
    "C01", "C02", "C04", "C05", "C06", "C07", "C08", "C09", "C10",
]

QUEUE_VEHICLES = [
    ("TS09 AB 4821", "BlueDart Logistics", "Waiting", 42),
    ("KA03 MN 7712", "VRL Logistics", "Documents", 36),
    ("TS08 CD 1904", "Delhivery", "Slot Assigned", 29),
    ("AP28 EF 6032", "TCI Express", "Loading", 18),
    ("TS10 GH 8215", "Safexpress", "Waiting", 11),
]

YARD_VEHICLES = [
    ("TN09 BX 2210", "BlueDart Logistics", 252),
    ("TS12 LM 9087", "VRL Logistics", 168),
    ("MH12 PQ 4476", "Delhivery", 161),
    ("KA05 QR 1834", "TCI Express", 132),
    ("AP09 ST 5621", "Safexpress", 124),
    ("TS07 UV 8043", "DHL Supply Chain", 118),
    ("KA01 WX 2910", "Ecom Express", 111),
    ("MH14 YZ 7305", "BlueDart Logistics", 104),
    ("TN22 AB 6418", "VRL Logistics", 98),
    ("AP31 CD 2057", "Delhivery", 92),
    ("TS11 EF 4186", "TCI Express", 86),
    ("KA02 GH 9573", "Safexpress", 81),
    ("MH03 JK 6240", "DHL Supply Chain", 76),
    ("TN18 LM 3952", "Ecom Express", 71),
    ("AP16 NP 8074", "BlueDart Logistics", 66),
    ("TS05 QR 1429", "VRL Logistics", 61),
    ("KA04 ST 5381", "Delhivery", 56),
    ("MH20 UV 9163", "TCI Express", 51),
    ("TN10 WX 2748", "Safexpress", 46),
    ("AP07 YZ 6830", "DHL Supply Chain", 41),
    ("TS14 AB 3596", "Ecom Express", 37),
    ("KA06 CD 7201", "BlueDart Logistics", 34),
    ("MH08 EF 4917", "VRL Logistics", 31),
    ("TN15 GH 8624", "Delhivery", 28),
]

EXITED_VEHICLES = [
    ("AP10 JK 4201", "TCI Express", 114, 1),
    ("TS06 LM 7832", "Safexpress", 96, 1),
    ("KA09 NP 1547", "DHL Supply Chain", 142, 2),
    ("MH16 QR 6028", "Ecom Express", 88, 2),
    ("TN04 ST 9316", "BlueDart Logistics", 127, 3),
    ("AP22 UV 3760", "VRL Logistics", 105, 4),
    ("TS02 WX 8459", "Delhivery", 153, 5),
    ("KA08 YZ 2173", "TCI Express", 99, 6),
]

ICON = {
    "truck": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M1 5h13v11H1zM14 9h4l4 4v3h-8z"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    "queue": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h16M4 12h16M4 18h10"/></svg>',
    "grid": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/></svg>',
    "clock": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "alert": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/></svg>',
    "exit": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H4V3h5M16 17l5-5-5-5M21 12H9"/></svg>',
    "history": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 8v4l3 2"/></svg>',
    "chart": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/></svg>',
    "logo": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17V7l9-4 9 4v10l-9 4z"/><path d="M12 3v18M3 7l9 4 9-4"/></svg>',
}


def create_mock_vehicles() -> list[Vehicle]:
    now = datetime.now().replace(second=0, microsecond=0)
    vehicles: list[Vehicle] = []

    for vehicle, carrier, status, dwell in QUEUE_VEHICLES:
        entered = now - timedelta(minutes=dwell)
        vehicles.append({
            "pass_id": uuid4().hex[:12].upper(),
            "vehicle": vehicle,
            "carrier": carrier,
            "goods": "General freight",
            "arrival": entered.strftime("%I:%M %p"),
            "entry_time": entered.isoformat(),
            "exit_time": "",
            "status": status,
            "location": "queue",
            "slot": "",
            "dwell_minutes": dwell,
            "turnaround_minutes": 0,
        })

    for (vehicle, carrier, dwell), slot in zip(YARD_VEHICLES, OCCUPIED_SLOT_IDS):
        entered = now - timedelta(minutes=dwell)
        vehicles.append({
            "pass_id": uuid4().hex[:12].upper(),
            "vehicle": vehicle,
            "carrier": carrier,
            "goods": "General freight",
            "arrival": entered.strftime("%I:%M %p"),
            "entry_time": entered.isoformat(),
            "exit_time": "",
            "status": "Inside",
            "location": "yard",
            "slot": slot,
            "dwell_minutes": dwell,
            "turnaround_minutes": 0,
        })

    for vehicle, carrier, turnaround, days_ago in EXITED_VEHICLES:
        exited = now - timedelta(days=days_ago, hours=2)
        entered = exited - timedelta(minutes=turnaround)
        vehicles.append({
            "pass_id": uuid4().hex[:12].upper(),
            "vehicle": vehicle,
            "carrier": carrier,
            "goods": "General freight",
            "arrival": entered.strftime("%I:%M %p"),
            "entry_time": entered.isoformat(),
            "exit_time": exited.isoformat(),
            "status": "Exited",
            "location": "exited",
            "slot": "",
            "dwell_minutes": turnaround,
            "turnaround_minutes": turnaround,
        })

    return vehicles


def create_mock_activity() -> list[Activity]:
    now = datetime.now()
    return [
        {"time": (now - timedelta(minutes=3)).strftime("%I:%M %p"), "text": "TS08 CD 1904 joined the vehicle queue", "kind": "queue"},
        {"time": (now - timedelta(minutes=7)).strftime("%I:%M %p"), "text": "TS10 GH 8215 entered the yard", "kind": "enter"},
        {"time": (now - timedelta(minutes=12)).strftime("%I:%M %p"), "text": "KA03 MN 7712 documents checked", "kind": "doc"},
        {"time": (now - timedelta(minutes=18)).strftime("%I:%M %p"), "text": "TS12 LM 9087 assigned to slot B01", "kind": "slot"},
    ]
