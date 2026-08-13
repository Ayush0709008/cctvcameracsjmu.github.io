from __future__ import annotations

import csv
import json
import os
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from config import DATABASE_URL, EXPORT_DIR, REID_SIMILARITY_THRESHOLD, SNAPSHOT_DIR


class Base(DeclarativeBase):
    pass


class PersonProfile(Base):
    """Person Re-ID Profile table tracking unique individuals and visit history."""

    __tablename__ = "person_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    person_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=True, default="Anonymous Visitor")
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="VISITOR")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="REGULAR")
    notes: Mapped[str] = mapped_column(String(255), nullable=True, default="")
    first_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now().astimezone())
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now().astimezone())
    total_visits: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    total_in: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_out: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    feature_sig: Mapped[str] = mapped_column(Text, nullable=True)


class VehicleWatchlist(Base):
    """Vehicle License Plate Watchlist & Blacklist registry."""

    __tablename__ = "vehicle_watchlist"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    plate_text: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="BLACKLIST")
    owner_name: Mapped[str] = mapped_column(String(100), nullable=True, default="Unknown")
    notes: Mapped[str] = mapped_column(String(255), nullable=True, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now().astimezone())


class CampusAccessLog(Base):
    """Comprehensive Access Audit Log model with multi-camera, threat engine, speed velocity, and ANPR fields."""

    __tablename__ = "campus_access_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True, default=lambda: datetime.now().astimezone())
    camera_id: Mapped[str] = mapped_column(String(50), nullable=False, default="cam_1")
    track_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    person_code: Mapped[str] = mapped_column(String(50), nullable=True, default="N/A")
    visit_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    object_type: Mapped[str] = mapped_column(String(50), nullable=False)
    direction: Mapped[str] = mapped_column(String(20), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    speed_kmh: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    skin_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=100.0)
    is_masked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    threat_status: Mapped[str] = mapped_column(String(50), nullable=False, default="NORMAL")
    threat_category: Mapped[str] = mapped_column(String(50), nullable=False, default="NORMAL")
    severity_level: Mapped[str] = mapped_column(String(20), nullable=False, default="LOW")
    license_plate: Mapped[str] = mapped_column(String(50), nullable=True, default="N/A")
    snapshot_path: Mapped[str] = mapped_column(String(255), nullable=False)


class IncidentDispatch(Base):
    """Security Patrol Unit Dispatch Log model."""

    __tablename__ = "incident_dispatches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now().astimezone())
    log_id: Mapped[int] = mapped_column(Integer, nullable=False)
    camera_id: Mapped[str] = mapped_column(String(50), nullable=False, default="cam_1")
    unit_name: Mapped[str] = mapped_column(String(100), nullable=False, default="Patrol Unit 1 Alpha")
    officer_name: Mapped[str] = mapped_column(String(100), nullable=False, default="Officer Sharma")
    threat_type: Mapped[str] = mapped_column(String(100), nullable=False, default="WEAPON_ALERT")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="DISPATCHED")
    notes: Mapped[str] = mapped_column(String(255), nullable=True, default="")


# Initialize SQLAlchemy Engine & Session Factory
engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    """Initialize database tables and perform auto-migration for missing columns."""
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        from sqlalchemy import inspect, text
        inspector = inspect(conn)
        columns = [col["name"] for col in inspector.get_columns("campus_access_logs")]

        migrations = [
            ("camera_id", "VARCHAR(50) DEFAULT 'cam_1'"),
            ("person_code", "VARCHAR(50) DEFAULT 'N/A'"),
            ("visit_count", "INTEGER DEFAULT 1"),
            ("confidence", "FLOAT DEFAULT 0.0"),
            ("speed_kmh", "FLOAT DEFAULT 0.0"),
            ("skin_ratio", "FLOAT DEFAULT 100.0"),
            ("is_masked", "BOOLEAN DEFAULT 0"),
            ("threat_status", "VARCHAR(50) DEFAULT 'NORMAL'"),
            ("threat_category", "VARCHAR(50) DEFAULT 'NORMAL'"),
            ("severity_level", "VARCHAR(20) DEFAULT 'LOW'"),
            ("license_plate", "VARCHAR(50) DEFAULT 'N/A'"),
        ]

        for col_name, col_type in migrations:
            if col_name not in columns:
                conn.execute(text(f"ALTER TABLE campus_access_logs ADD COLUMN {col_name} {col_type}"))
                conn.commit()

        # Migrate person_profiles table columns
        if "person_profiles" in inspector.get_table_names():
            p_columns = [col["name"] for col in inspector.get_columns("person_profiles")]
            p_migrations = [
                ("full_name", "VARCHAR(150) DEFAULT 'Anonymous Visitor'"),
                ("role", "VARCHAR(50) DEFAULT 'VISITOR'"),
                ("status", "VARCHAR(50) DEFAULT 'REGULAR'"),
                ("notes", "VARCHAR(255) DEFAULT ''"),
            ]
            for col_name, col_type in p_migrations:
                if col_name not in p_columns:
                    conn.execute(text(f"ALTER TABLE person_profiles ADD COLUMN {col_name} {col_type}"))
                    conn.commit()


def process_person_reid(feature_sig_list: list[float], direction: str) -> tuple[str, int]:
    """Match or register a person feature vector against stored Person Profiles."""
    if not feature_sig_list:
        return ("PER-0001", 1)

    sig_arr = np.array(feature_sig_list, dtype=np.float32)
    norm = np.linalg.norm(sig_arr)
    if norm > 0:
        sig_arr = sig_arr / norm

    direction = direction.upper()
    now = datetime.now().astimezone()

    with SessionLocal() as session:
        profiles = session.query(PersonProfile).all()
        best_match: PersonProfile | None = None
        best_sim = -1.0

        for prof in profiles:
            if not prof.feature_sig:
                continue
            try:
                prof_arr = np.array(json.loads(prof.feature_sig), dtype=np.float32)
                p_norm = np.linalg.norm(prof_arr)
                if p_norm > 0:
                    prof_arr = prof_arr / p_norm
                sim = float(np.dot(sig_arr, prof_arr))
                if sim > best_sim:
                    best_sim = sim
                    best_match = prof
            except Exception:
                continue

        if best_match and best_sim >= REID_SIMILARITY_THRESHOLD:
            best_match.last_seen = now
            best_match.total_visits += 1
            if direction == "ENTRY":
                best_match.total_in += 1
            else:
                best_match.total_out += 1
            session.commit()
            session.refresh(best_match)
            return (best_match.person_code, best_match.total_visits)
        else:
            count = session.query(func.count(PersonProfile.id)).scalar() or 0
            code = f"PER-{(count + 1):04d}"
            new_prof = PersonProfile(
                person_code=code,
                first_seen=now,
                last_seen=now,
                total_visits=1,
                total_in=1 if direction == "ENTRY" else 0,
                total_out=1 if direction == "EXIT" else 0,
                feature_sig=json.dumps(feature_sig_list),
            )
            session.add(new_prof)
            session.commit()
            session.refresh(new_prof)
            return (new_prof.person_code, 1)


def check_plate_watchlist(plate_text: str) -> dict[str, str] | None:
    """Check if a license plate exists in the Watchlist/Blacklist registry."""
    if not plate_text or plate_text in {"N/A", "NO PLATE DETECTED"}:
        return None

    clean_plate = plate_text.strip().upper()
    with SessionLocal() as session:
        match = session.query(VehicleWatchlist).filter(VehicleWatchlist.plate_text == clean_plate).first()
        if match:
            return {
                "plate_text": match.plate_text,
                "status": match.status,
                "owner_name": match.owner_name,
                "notes": match.notes,
            }
    return None


def add_watchlist_entry(plate_text: str, status: str = "BLACKLIST", owner_name: str = "Unknown", notes: str = "") -> dict[str, Any]:
    """Add or update a vehicle plate in the Watchlist registry."""
    clean_plate = plate_text.strip().upper()
    status = status.strip().upper()

    with SessionLocal() as session:
        existing = session.query(VehicleWatchlist).filter(VehicleWatchlist.plate_text == clean_plate).first()
        if existing:
            existing.status = status
            existing.owner_name = owner_name
            existing.notes = notes
            session.commit()
            return {"ok": True, "action": "updated", "plate": clean_plate}
        else:
            entry = VehicleWatchlist(plate_text=clean_plate, status=status, owner_name=owner_name, notes=notes)
            session.add(entry)
            session.commit()
            return {"ok": True, "action": "added", "plate": clean_plate}


def remove_watchlist_entry(plate_text: str) -> bool:
    """Remove a vehicle plate from the Watchlist registry."""
    clean_plate = plate_text.strip().upper()
    with SessionLocal() as session:
        existing = session.query(VehicleWatchlist).filter(VehicleWatchlist.plate_text == clean_plate).first()
        if existing:
            session.delete(existing)
            session.commit()
            return True
    return False


def get_watchlist() -> list[dict[str, Any]]:
    """Get all vehicle watchlist entries."""
    with SessionLocal() as session:
        entries = session.query(VehicleWatchlist).order_by(VehicleWatchlist.created_at.desc()).all()
        return [
            {
                "id": e.id,
                "plate_text": e.plate_text,
                "status": e.status,
                "owner_name": e.owner_name,
                "notes": e.notes,
                "created_at": e.created_at.isoformat(),
            }
            for e in entries
        ]


def get_frequent_visitors(limit: int = 50) -> list[dict[str, Any]]:
    """Get top returning visitors from Person Re-ID directory."""
    with SessionLocal() as session:
        profiles = session.query(PersonProfile).order_by(PersonProfile.total_visits.desc()).limit(limit).all()
        return [
            {
                "id": p.id,
                "person_code": p.person_code,
                "full_name": getattr(p, "full_name", "Anonymous Visitor") or "Anonymous Visitor",
                "role": getattr(p, "role", "VISITOR") or "VISITOR",
                "status": getattr(p, "status", "REGULAR") or "REGULAR",
                "notes": getattr(p, "notes", "") or "",
                "total_visits": p.total_visits,
                "total_in": p.total_in,
                "total_out": p.total_out,
                "first_seen": p.first_seen.isoformat() if p.first_seen else "",
                "last_seen": p.last_seen.isoformat() if p.last_seen else "",
            }
            for p in profiles
        ]


def add_person_profile(
    person_code: str,
    full_name: str = "Anonymous Visitor",
    role: str = "VISITOR",
    status: str = "REGULAR",
    notes: str = "",
) -> dict[str, Any]:
    """Create a new Person Re-ID Profile entry."""
    clean_code = person_code.strip().upper()
    now = datetime.now().astimezone()
    with SessionLocal() as session:
        existing = session.query(PersonProfile).filter(PersonProfile.person_code == clean_code).first()
        if existing:
            existing.full_name = full_name
            existing.role = role
            existing.status = status
            existing.notes = notes
            existing.last_seen = now
            session.commit()
            return {"ok": True, "action": "updated", "person_code": clean_code}
        else:
            profile = PersonProfile(
                person_code=clean_code,
                full_name=full_name,
                role=role,
                status=status,
                notes=notes,
                first_seen=now,
                last_seen=now,
                total_visits=1,
            )
            session.add(profile)
            session.commit()
            return {"ok": True, "action": "added", "person_code": clean_code}


def update_person_profile(
    person_code: str,
    full_name: str,
    role: str,
    status: str,
    notes: str = "",
) -> bool:
    """Update details of an existing Person Re-ID Profile."""
    clean_code = person_code.strip().upper()
    with SessionLocal() as session:
        profile = session.query(PersonProfile).filter(PersonProfile.person_code == clean_code).first()
        if profile:
            profile.full_name = full_name
            profile.role = role
            profile.status = status
            profile.notes = notes
            session.commit()
            return True
    return False


def delete_person_profile(person_code: str) -> bool:
    """Delete a Person Re-ID Profile from database."""
    clean_code = person_code.strip().upper()
    with SessionLocal() as session:
        profile = session.query(PersonProfile).filter(PersonProfile.person_code == clean_code).first()
        if profile:
            session.delete(profile)
            session.commit()
            return True
    return False


def delete_all_person_profiles() -> dict[str, Any]:
    """Delete all Person Re-ID Profiles from database."""
    try:
        with SessionLocal() as session:
            count = session.query(PersonProfile).delete()
            session.commit()
            return {"ok": True, "deleted_profiles": count}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def delete_all_access_logs() -> dict[str, Any]:
    """Purge all snapshot files and clear all campus access logs."""
    deleted_files = 0
    deleted_rows = 0

    try:
        with SessionLocal() as session:
            records = session.query(CampusAccessLog.snapshot_path).all()
            for (fname,) in records:
                if fname:
                    path = SNAPSHOT_DIR / fname
                    if not path.exists():
                        path = SNAPSHOT_DIR / Path(fname).name
                    if path.exists():
                        try:
                            path.unlink()
                            deleted_files += 1
                        except OSError:
                            pass
            deleted_rows = session.query(CampusAccessLog).delete()
            session.commit()

        return {"ok": True, "deleted_logs": deleted_rows, "deleted_files": deleted_files}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def delete_access_log(log_id: int) -> bool:
    """Delete a single access log record by ID and its snapshot image."""
    try:
        with SessionLocal() as session:
            record = session.query(CampusAccessLog).filter(CampusAccessLog.id == log_id).first()
            if record:
                if record.snapshot_path:
                    path = SNAPSHOT_DIR / record.snapshot_path
                    if not path.exists():
                        path = SNAPSHOT_DIR / Path(record.snapshot_path).name
                    if path.exists():
                        try:
                            path.unlink()
                        except OSError:
                            pass
                session.delete(record)
                session.commit()
                return True
        return False
    except Exception:
        return False



def get_hourly_traffic_stats() -> list[int]:
    """Get 24-hour histogram counts of access events."""
    hourly_counts = [0] * 24
    with SessionLocal() as session:
        logs = session.query(CampusAccessLog.timestamp).all()
        for (ts,) in logs:
            if ts:
                hourly_counts[ts.hour] += 1
    return hourly_counts


def trigger_emergency_lockdown(reason: str = "MANUAL OPERATOR LOCKDOWN") -> dict[str, Any]:
    """Log emergency lockdown event to security audit DB."""
    now = datetime.now().astimezone()
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(dummy_frame, "EMERGENCY LOCKDOWN ACTIVE", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)

    log = log_event(
        track_id=9999,
        object_type="system",
        direction="ENTRY",
        frame=dummy_frame,
        bbox=(0, 0, 640, 480),
        confidence=1.0,
        camera_id="ALL",
        person_code="SYS-LOCKDOWN",
        visit_count=1,
        is_masked=True,
        threat_status=f"EMERGENCY LOCKDOWN: {reason}",
        threat_category="CRITICAL_LOCKDOWN",
        severity_level="CRITICAL",
        license_plate="EMERGENCY",
    )
    return {"ok": True, "log_id": log.id, "timestamp": now.isoformat()}


def dispatch_officer(
    log_id: int,
    camera_id: str = "cam_1",
    unit_name: str = "Patrol Unit 1 Alpha",
    officer_name: str = "Officer Sharma",
    threat_type: str = "WEAPON_ALERT",
    notes: str = "",
) -> dict[str, Any]:
    """Record security patrol unit dispatch to security audit DB."""
    now = datetime.now().astimezone()
    with SessionLocal() as session:
        dispatch = IncidentDispatch(
            timestamp=now,
            log_id=log_id,
            camera_id=camera_id,
            unit_name=unit_name,
            officer_name=officer_name,
            threat_type=threat_type,
            status="DISPATCHED",
            notes=notes,
        )
        session.add(dispatch)
        session.commit()
        session.refresh(dispatch)
        return {
            "ok": True,
            "dispatch_id": dispatch.id,
            "unit_name": dispatch.unit_name,
            "officer_name": dispatch.officer_name,
            "status": dispatch.status,
            "timestamp": now.isoformat(),
        }


def get_recent_dispatches(limit: int = 20) -> list[dict[str, Any]]:
    """Retrieve recent officer dispatches."""
    with SessionLocal() as session:
        items = session.query(IncidentDispatch).order_by(IncidentDispatch.timestamp.desc()).limit(limit).all()
        return [
            {
                "id": d.id,
                "timestamp": d.timestamp.isoformat() if d.timestamp else "",
                "log_id": d.log_id,
                "camera_id": d.camera_id,
                "unit_name": d.unit_name,
                "officer_name": d.officer_name,
                "threat_type": d.threat_type,
                "status": d.status,
                "notes": d.notes,
            }
            for d in items
        ]



def purge_old_data(days: int = 30) -> dict:
    """Purge ROI snapshots and log entries older than N days."""
    cutoff = datetime.now().astimezone() - timedelta(days=days)
    deleted_files = 0
    deleted_rows = 0

    try:
        with SessionLocal() as session:
            # We need to find the files to delete first before dropping the rows
            old_records = session.query(CampusAccessLog.snapshot_path).filter(CampusAccessLog.timestamp < cutoff).all()
            
            # 2. Delete physical files
            for (fname,) in old_records:
                if fname:
                    path = SNAPSHOT_DIR / fname
                    if not path.exists():
                        path = SNAPSHOT_DIR / Path(fname).name
                    if path.exists():
                        try:
                            path.unlink()
                            deleted_files += 1
                        except OSError:
                            pass
                            
            # 3. Delete database rows
            deleted_rows = session.query(CampusAccessLog).filter(CampusAccessLog.timestamp < cutoff).delete()
            session.commit()

        return {"ok": True, "deleted_logs": deleted_rows, "deleted_files": deleted_files}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def log_event(
    track_id: int,
    object_type: str,
    direction: str,
    frame: Any,
    bbox: tuple[float, float, float, float] | list[float],
    confidence: float = 0.0,
    camera_id: str = "cam_1",
    person_code: str = "N/A",
    visit_count: int = 1,
    speed_kmh: float = 0.0,
    skin_ratio: float = 100.0,
    is_masked: bool = False,
    threat_status: str = "NORMAL",
    threat_category: str = "NORMAL",
    severity_level: str = "LOW",
    license_plate: str = "N/A",
) -> CampusAccessLog:
    """Save cropped snapshot ROI and log rich event record to SQLite DB."""
    direction = str(direction).upper().strip()
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)

    h, w = frame.shape[:2]
    x1 = max(0, min(w - 1, int(bbox[0])))
    y1 = max(0, min(h - 1, int(bbox[1])))
    x2 = max(x1 + 1, min(w, int(bbox[2])))
    y2 = max(y1 + 1, min(h, int(bbox[3])))

    crop = frame[y1:y2, x1:x2]

    now = datetime.now().astimezone()
    filename = f"{now.strftime('%Y%m%d_%H%M%S_%f')[:20]}_{camera_id}_tr{track_id}_{object_type}_{direction.lower()}.jpg"
    snapshot_filepath = SNAPSHOT_DIR / filename

    if crop.size > 0:
        cv2.imwrite(str(snapshot_filepath), crop)
    else:
        cv2.imwrite(str(snapshot_filepath), frame)

    rel_snapshot_path = snapshot_filepath.name

    with SessionLocal() as session:
        log_entry = CampusAccessLog(
            timestamp=now,
            camera_id=camera_id,
            track_id=track_id,
            person_code=person_code,
            visit_count=visit_count,
            object_type=object_type,
            direction=direction,
            confidence=float(confidence),
            speed_kmh=float(speed_kmh),
            skin_ratio=float(skin_ratio),
            is_masked=is_masked,
            threat_status=threat_status,
            threat_category=threat_category,
            severity_level=severity_level,
            license_plate=license_plate,
            snapshot_path=rel_snapshot_path,
        )
        session.add(log_entry)
        session.commit()
        session.refresh(log_entry)
        return log_entry


def get_recent_logs(limit: int = 50, camera_id: str | None = None) -> list[dict[str, Any]]:
    """Retrieve recent access logs ordered by latest first."""
    with SessionLocal() as session:
        query = session.query(CampusAccessLog)
        if camera_id and camera_id != "ALL":
            query = query.filter(CampusAccessLog.camera_id == camera_id)

        logs = query.order_by(CampusAccessLog.timestamp.desc()).limit(limit).all()
        return [
            {
                "id": log.id,
                "timestamp": log.timestamp.isoformat() if log.timestamp else "",
                "camera_id": log.camera_id,
                "cam_id": log.camera_id,
                "track_id": log.track_id,
                "person_code": log.person_code,
                "visit_count": log.visit_count,
                "object_type": log.object_type,
                "object_class": log.object_type,
                "direction": log.direction,
                "confidence": round(log.confidence, 2),
                "speed_kmh": round(getattr(log, "speed_kmh", 0.0), 1),
                "skin_ratio": round(getattr(log, "skin_ratio", 100.0), 1),
                "is_masked": log.is_masked,
                "threat_status": log.threat_status,
                "threat_level": log.severity_level or log.threat_status,
                "threat_category": log.threat_category,
                "severity_level": log.severity_level,
                "license_plate": log.license_plate,
                "anpr_plate": log.license_plate,
                "snapshot_path": log.snapshot_path,
                "crop_path": log.snapshot_path,
            }
            for log in logs
        ]


def get_threat_alerts(limit: int = 20) -> list[dict[str, Any]]:
    """Retrieve high-risk threat security alert logs."""
    with SessionLocal() as session:
        logs = (
            session.query(CampusAccessLog)
            .filter(CampusAccessLog.threat_status != "NORMAL")
            .order_by(CampusAccessLog.timestamp.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": log.id,
                "timestamp": log.timestamp.isoformat() if log.timestamp else "",
                "camera_id": log.camera_id,
                "cam_id": log.camera_id,
                "track_id": log.track_id,
                "person_code": log.person_code,
                "object_type": log.object_type,
                "object_class": log.object_type,
                "threat_status": log.threat_status,
                "threat_type": log.threat_category,
                "threat_category": log.threat_category,
                "threat_level": log.severity_level or log.threat_status,
                "severity_level": log.severity_level,
                "is_masked": log.is_masked,
                "license_plate": log.license_plate,
                "anpr_plate": log.license_plate,
                "snapshot_path": log.snapshot_path,
                "crop_path": log.snapshot_path,
            }
            for log in logs
        ]


def get_log_stats() -> dict[str, Any]:
    """Retrieve summary statistics."""
    with SessionLocal() as session:
        total_events = session.query(func.count(CampusAccessLog.id)).scalar() or 0
        total_in = session.query(func.count(CampusAccessLog.id)).filter(CampusAccessLog.direction == "ENTRY").scalar() or 0
        total_out = session.query(func.count(CampusAccessLog.id)).filter(CampusAccessLog.direction == "EXIT").scalar() or 0
        total_threats = session.query(func.count(CampusAccessLog.id)).filter(CampusAccessLog.threat_status != "NORMAL").scalar() or 0

        type_counts_query = session.query(CampusAccessLog.object_type, func.count(CampusAccessLog.id)).group_by(CampusAccessLog.object_type).all()
        by_type = {obj_type: count for obj_type, count in type_counts_query}

        return {
            "total_events": total_events,
            "total_entry": total_in,
            "total_exit": total_out,
            "total_threats": total_threats,
            "by_object_type": by_type,
        }


def export_to_csv(output_path: str | Path | None = None) -> str:
    """Export database access logs to CSV format."""
    if output_path is None:
        now = datetime.now().astimezone()
        output_path = EXPORT_DIR / f"campus_gate_logs_{now.strftime('%Y%m%d_%H%M%S')}.csv"
    else:
        output_path = Path(output_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with SessionLocal() as session:
        logs = session.query(CampusAccessLog).order_by(CampusAccessLog.timestamp.asc()).all()

        with open(output_path, mode="w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([
                "ID", "Timestamp (UTC)", "Camera ID", "Track ID", "Person Code",
                "Visit Count", "Object Type", "Direction", "Confidence", "Speed (km/h)",
                "Is Masked", "Threat Status", "Threat Category", "Severity Level",
                "License Plate", "Snapshot Path"
            ])
            for log in logs:
                writer.writerow([
                    log.id, log.timestamp.isoformat(), log.camera_id, log.track_id,
                    log.person_code, log.visit_count, log.object_type, log.direction,
                    f"{log.confidence:.2f}", getattr(log, "speed_kmh", 0.0), log.is_masked,
                    log.threat_status, log.threat_category, log.severity_level,
                    log.license_plate, log.snapshot_path
                ])

    return str(output_path)
