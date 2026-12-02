from dataclasses import dataclass


@dataclass(frozen=True)
class ParkingSlot:
    slot_id: str
    nearest_dock: str
    distance_to_dock_m: int
    max_vehicle_type: str
    status: str
    congestion_score: float


def is_compatible(vehicle_type: str, slot_vehicle_type: str) -> bool:
    if vehicle_type == slot_vehicle_type:
        return True
    return vehicle_type == "container_truck" and slot_vehicle_type == "truck"


class YardEnvironment:
    """Applies hard slot availability and vehicle-type constraints."""

    def __init__(self, slots: list[dict]):
        self._slots = {
            row["slot_id"]: ParkingSlot(
                slot_id=row["slot_id"],
                nearest_dock=row["nearest_dock"],
                distance_to_dock_m=int(row["distance_to_dock_m"]),
                max_vehicle_type=row["max_vehicle_type"],
                status=row["status"],
                congestion_score=float(row["congestion_score"]),
            )
            for row in slots
        }

    def available_slots(self, vehicle_type: str, target_dock: str) -> list[ParkingSlot]:
        return [
            slot
            for slot in self._slots.values()
            if slot.status == "available"
            and slot.nearest_dock == target_dock
            and is_compatible(vehicle_type, slot.max_vehicle_type)
        ]

    def reserve(self, slot_id: str, vehicle_type: str, target_dock: str) -> ParkingSlot:
        slot = self._slots.get(slot_id)
        if slot is None or slot not in self.available_slots(vehicle_type, target_dock):
            raise ValueError(f"Slot {slot_id!r} is not available and compatible.")
        reserved = ParkingSlot(
            slot_id=slot.slot_id,
            nearest_dock=slot.nearest_dock,
            distance_to_dock_m=slot.distance_to_dock_m,
            max_vehicle_type=slot.max_vehicle_type,
            status="occupied",
            congestion_score=slot.congestion_score,
        )
        self._slots[slot_id] = reserved
        return reserved
