import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.iot.mqtt_service import mqtt_bridge
from app.ml.vision_cv import analyze_crop_disease, analyze_weeds, generate_sample_image_bytes
from app.models.farm import FarmZone, RobotTask, RobotUnit
from app.schemas.farm import RobotCommandRequest, RobotTaskOut, RobotUnitOut, VisionAnalysisOut

router = APIRouter(prefix="/robots", tags=["Autonomous Robots"])


@router.get("/")
def get_robots_overview(db: Session = Depends(get_db)):
    robots = db.scalars(select(RobotUnit).order_by(RobotUnit.id.asc())).all()
    tasks = db.scalars(select(RobotTask).order_by(RobotTask.updated_at.desc()).limit(20)).all()
    zones = db.scalars(select(FarmZone).order_by(FarmZone.id.asc())).all()
    return {
        "simulation_notice": (
            "SAFE SIMULATION MODE: Robot commands update virtual fleet states and simulated telemetry only. "
            "No physical autonomous robot is connected unless HARDWARE_BRIDGE_ENABLED=true."
        ),
        "hardware_bridge_enabled": settings.HARDWARE_BRIDGE_ENABLED,
        "robots": [RobotUnitOut.model_validate(r) for r in robots],
        "tasks": [RobotTaskOut.model_validate(t) for t in tasks],
        "zones": [{"id": z.id, "code": z.code, "name": z.name, "crop_type": z.crop_type} for z in zones],
    }


@router.post("/{robot_id}/command")
def dispatch_robot_command(robot_id: int, cmd: RobotCommandRequest, db: Session = Depends(get_db)):
    robot = db.get(RobotUnit, robot_id)
    if not robot:
        raise HTTPException(status_code=404, detail="Robot unit not found")

    zone = db.get(FarmZone, cmd.zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Target zone not found")

    now = datetime.now(timezone.utc)
    robot.zone_id = zone.id

    action_map = {
        "start_seeding": ("Active", f"Simulated precision seeding ({cmd.crop_seed}) in {zone.code}", "seeding"),
        "start_weeding": ("Active", f"Simulated mechanical weeding pass in {zone.code}", "weeding"),
        "start_irrigation": ("Active", f"Simulated targeted drip irrigation ({cmd.irrigation_liters}L) in {zone.code}", "irrigation"),
        "start_scouting": ("Active", f"Simulated multispectral crop scouting in {zone.code}", "scouting"),
        "return_to_charge": ("Charging", f"Docking at {zone.code} solar canopy charger", None),
        "pause": ("Idle", f"Paused safely in {zone.code} (Simulation)", None),
    }
    if cmd.action not in action_map:
        raise HTTPException(status_code=400, detail=f"Unsupported action: {cmd.action}")

    new_status, activity, task_type = action_map[cmd.action]
    robot.status = new_status
    robot.current_activity = activity
    robot.solar_charging = new_status == "Charging" or robot.battery_pct < 85.0
    if task_type:
        robot.task_completion_pct = 5.0
    robot.updated_at = now

    created_task = None
    if task_type:
        details = {}
        if task_type == "seeding":
            details = {
                "crop_seed": cmd.crop_seed,
                "seed_quantity_kg": cmd.seed_quantity_kg,
                "plant_spacing_cm": cmd.plant_spacing_cm,
            }
        elif task_type == "irrigation":
            details = {"water_allocated_liters": cmd.irrigation_liters, "target_moisture_pct": zone.target_moisture_pct}
            zone.irrigation_active = True
        elif task_type == "weeding":
            details = {"mode": "Optical-Mechanical Rotary Hoe", "herbicide_used": False}
        elif task_type == "scouting":
            details = {"scan_mode": "RGB + Chlorophyll Index", "zone_crop": zone.crop_type}

        created_task = RobotTask(
            robot_id=robot.id,
            zone_id=zone.id,
            task_type=task_type,
            title=activity,
            status="in_progress",
            progress_pct=5.0,
            details_json=json.dumps(details),
            is_simulated=True,
        )
        db.add(created_task)

    db.commit()
    db.refresh(robot)
    if created_task:
        db.refresh(created_task)

    mqtt_bridge.publish(
        f"solarfarm/robots/{robot.code}/telemetry",
        {"robot_code": robot.code, "status": robot.status, "activity": robot.current_activity, "simulated": True},
        is_simulated=True,
    )

    return {
        "message": f"Simulated command '{cmd.action}' accepted for {robot.name}.",
        "robot": RobotUnitOut.model_validate(robot),
        "task": RobotTaskOut.model_validate(created_task) if created_task else None,
        "is_simulated": True,
    }


@router.post("/vision/analyze", response_model=VisionAnalysisOut)
async def analyze_uploaded_image(
    mode: str = Query(default="weed", pattern="^(weed|disease)$"),
    file: UploadFile = File(...),
):
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded image is empty")
    try:
        result = analyze_weeds(raw) if mode == "weed" else analyze_crop_disease(raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return VisionAnalysisOut(**result)


@router.get("/vision/sample/{kind}")
def get_sample_vision_image(kind: str):
    if kind not in {"weed", "disease"}:
        raise HTTPException(status_code=400, detail="Sample kind must be 'weed' or 'disease'")
    img_bytes = generate_sample_image_bytes(kind)
    return Response(content=img_bytes, media_type="image/jpeg")


@router.post("/vision/analyze-sample/{kind}", response_model=VisionAnalysisOut)
def analyze_sample_image(kind: str):
    if kind not in {"weed", "disease"}:
        raise HTTPException(status_code=400, detail="Sample kind must be 'weed' or 'disease'")
    raw = generate_sample_image_bytes(kind)
    result = analyze_weeds(raw) if kind == "weed" else analyze_crop_disease(raw)
    return VisionAnalysisOut(**result)
