from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from stations import (
    initialize_database,
    get_all_stations,
    get_connection
)

app = FastAPI(
    title="SwapSense API",
    description="EV Battery Swapping Station Backend",
    version="1.0.0"
)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StationCreate(BaseModel):
    name: str
    latitude: float
    longitude: float
    total_batteries: int = Field(ge=0)
    available_batteries: int = Field(ge=0)


class BatteryUpdate(BaseModel):
    available_batteries: int = Field(ge=0)


@app.on_event("startup")
def startup():
    initialize_database()


@app.get("/")
def home():
    return {
        "message": "Welcome to SwapSense Backend"
    }


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "project": "SwapSense",
        "message": "Backend is running successfully"
    }


@app.get("/api/stations")
def list_stations():
    stations = get_all_stations()

    return {
        "count": len(stations),
        "stations": stations
    }


@app.post("/api/stations")
def add_station(station: StationCreate):

    if station.available_batteries > station.total_batteries:
        raise HTTPException(
            status_code=400,
            detail="Available batteries cannot exceed total batteries"
        )

    conn = get_connection()

    cursor = conn.execute(
        """
        INSERT INTO stations
        (name, latitude, longitude, total_batteries, available_batteries)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            station.name,
            station.latitude,
            station.longitude,
            station.total_batteries,
            station.available_batteries
        )
    )

    conn.commit()
    station_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Station added successfully",
        "station_id": station_id
    }


@app.patch("/api/stations/{station_id}/batteries")
def update_batteries(
    station_id: int,
    update: BatteryUpdate
):

    conn = get_connection()

    station = conn.execute(
        "SELECT * FROM stations WHERE id = ?",
        (station_id,)
    ).fetchone()

    if station is None:
        conn.close()

        raise HTTPException(
            status_code=404,
            detail="Station not found"
        )

    if update.available_batteries > station["total_batteries"]:
        conn.close()

        raise HTTPException(
            status_code=400,
            detail="Available batteries cannot exceed total batteries"
        )

    conn.execute(
        """
        UPDATE stations
        SET available_batteries = ?
        WHERE id = ?
        """,
        (update.available_batteries, station_id)
    )

    conn.commit()
    conn.close()

    return {
        "message": "Battery inventory updated successfully",
        "station_id": station_id,
        "available_batteries": update.available_batteries
    }