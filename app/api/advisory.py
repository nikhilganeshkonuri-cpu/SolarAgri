from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.farm import AdvisoryLog
from app.schemas.farm import (
    AdvisoryChatRequest,
    AdvisoryInput,
    AdvisoryReportOut,
    ChatResponseOut,
)
from app.services.advisory_service import (
    ADVISORY_DISCLAIMER,
    chat_with_agrismart,
    generate_structured_advisory,
)

router = APIRouter(prefix="/advisory", tags=["AI Crop Advisory"])


@router.post("/report", response_model=AdvisoryReportOut)
def create_advisory_report(payload: AdvisoryInput):
    return generate_structured_advisory(payload)


@router.post("/chat", response_model=ChatResponseOut)
async def ask_agrismart(payload: AdvisoryChatRequest, db: Session = Depends(get_db)):
    answer, engine_mode, report = await chat_with_agrismart(
        question=payload.question,
        data=payload.advisory_input,
        disease_context=payload.disease_context,
    )
    log = AdvisoryLog(
        crop_name=payload.advisory_input.crop_name,
        soil_type=payload.advisory_input.soil_type,
        question=payload.question,
        response_summary=answer[:800],
        engine_mode=engine_mode,
    )
    db.add(log)
    db.commit()

    return ChatResponseOut(
        answer=answer,
        engine_mode=engine_mode,
        structured_report=report,
        disclaimer=ADVISORY_DISCLAIMER,
    )


@router.get("/history")
def get_advisory_history(db: Session = Depends(get_db)):
    rows = db.scalars(select(AdvisoryLog).order_by(AdvisoryLog.created_at.desc()).limit(15)).all()
    return [
        {
            "id": r.id,
            "crop_name": r.crop_name,
            "soil_type": r.soil_type,
            "question": r.question,
            "response_summary": r.response_summary,
            "engine_mode": r.engine_mode,
            "created_at": r.created_at,
        }
        for r in rows
    ]
