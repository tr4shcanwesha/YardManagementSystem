"""Supabase persistence for vehicle entry records."""

import os
from datetime import datetime
from pathlib import Path
from typing import cast

import httpx
import streamlit as st
from dotenv import load_dotenv
from postgrest.exceptions import APIError
from supabase import Client, create_client

from data import Vehicle


ROOT = Path(__file__).resolve().parent


class DatabaseError(RuntimeError):
    """Raised when vehicle entry persistence is unavailable or fails."""


def _load_database_environment() -> None:
    load_dotenv(ROOT / ".env")
    load_dotenv(ROOT / "tests" / ".env")


@st.cache_resource
def _supabase_client() -> Client:
    _load_database_environment()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        raise DatabaseError(
            "Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in the environment "
            "or a local .env file."
        )
    try:
        return create_client(url, key)
    except (ValueError, httpx.HTTPError) as error:
        raise DatabaseError(f"Could not configure the Supabase client: {error}") from error


def save_vehicle_entry(vehicle: Vehicle) -> None:
    row = _to_database_row(vehicle)
    try:
        _supabase_client().table("vehicle_entries").insert(row).execute()
    except (APIError, httpx.HTTPError) as error:
        message = _describe_api_error("save the vehicle entry", error)
        raise DatabaseError(message) from error


def load_vehicle_entries() -> list[Vehicle]:
    try:
        response = (
            _supabase_client()
            .table("vehicle_entries")
            .select("*")
            .order("arrival_time")
            .execute()
        )
    except (APIError, httpx.HTTPError) as error:
        message = _describe_api_error("load vehicle entries", error)
        raise DatabaseError(message) from error
    return [_from_database_row(cast(dict[str, object], row)) for row in response.data]


def _describe_api_error(action: str, error: APIError | httpx.HTTPError) -> str:
    if isinstance(error, APIError) and error.code == "PGRST205":
        return (
            "Supabase cannot find public.vehicle_entries. Run "
            "supabase_schema.sql in the Supabase SQL Editor, then retry."
        )
    return f"Supabase could not {action}: {error}"


def _to_database_row(vehicle: Vehicle) -> dict[str, object]:
    return {
        "pass_id": vehicle["pass_id"],
        "vehicle_number": vehicle["vehicle"],
        "carrier": vehicle["carrier"],
        "goods": vehicle["goods"],
        "arrival_time": _to_database_timestamp(vehicle["entry_time"]),
        "exit_time": _to_database_timestamp(vehicle["exit_time"])
        if vehicle["exit_time"] else None,
        "status": vehicle["status"],
        "location": vehicle["location"],
        "parking_slot": vehicle["slot"] or None,
        "dwell_minutes": vehicle["dwell_minutes"],
        "turnaround_minutes": vehicle["turnaround_minutes"],
    }


def _from_database_row(row: dict[str, object]) -> Vehicle:
    entry_time = _from_database_timestamp(str(row["arrival_time"]))
    exit_time = (
        _from_database_timestamp(str(row["exit_time"]))
        if row.get("exit_time") else ""
    )
    return {
        "pass_id": str(row["pass_id"]),
        "vehicle": str(row["vehicle_number"]),
        "carrier": str(row["carrier"]),
        "goods": str(row["goods"]),
        "arrival": datetime.fromisoformat(entry_time).strftime("%I:%M %p"),
        "entry_time": entry_time,
        "exit_time": exit_time,
        "status": str(row["status"]),
        "location": str(row["location"]),
        "slot": str(row.get("parking_slot") or ""),
        "dwell_minutes": int(row["dwell_minutes"]),
        "turnaround_minutes": int(row["turnaround_minutes"]),
    }


def _to_database_timestamp(value: str) -> str:
    timestamp = datetime.fromisoformat(value)
    if timestamp.tzinfo is None:
        timestamp = timestamp.astimezone()
    return timestamp.isoformat()


def _from_database_timestamp(value: str) -> str:
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if timestamp.tzinfo is not None:
        timestamp = timestamp.astimezone().replace(tzinfo=None)
    return timestamp.isoformat()
