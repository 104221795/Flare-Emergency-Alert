from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.auth_service import require_operator_or_admin_dep
from backend.services.history_service import HistoryService

router = APIRouter(
    prefix="/api/history",
    tags=["history-actions"],
    dependencies=[Depends(require_operator_or_admin_dep)],
)


class PlanConversationRequest(BaseModel):
    planned_for: str


@router.post("/conversation/{conversation_id}/pin")
def pin_conversation(conversation_id: str, db: Session = Depends(get_db)):
    convo = HistoryService.pin_conversation(db, conversation_id, True)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.commit()
    return {"ok": True}


@router.post("/conversation/{conversation_id}/unpin")
def unpin_conversation(conversation_id: str, db: Session = Depends(get_db)):
    convo = HistoryService.pin_conversation(db, conversation_id, False)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.commit()
    return {"ok": True}


@router.post("/conversation/{conversation_id}/highlight")
def highlight_conversation(conversation_id: str, db: Session = Depends(get_db)):
    convo = HistoryService.highlight_conversation(db, conversation_id, True)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.commit()
    return {"ok": True}


@router.post("/conversation/{conversation_id}/unhighlight")
def unhighlight_conversation(conversation_id: str, db: Session = Depends(get_db)):
    convo = HistoryService.highlight_conversation(db, conversation_id, False)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.commit()
    return {"ok": True}


@router.post("/conversation/{conversation_id}/delete")
def delete_conversation(conversation_id: str, db: Session = Depends(get_db)):
    ok = HistoryService.soft_delete_conversation(db, conversation_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.commit()
    return {"ok": True}


@router.post("/conversation/{conversation_id}/restore")
def restore_conversation(conversation_id: str, db: Session = Depends(get_db)):
    ok = HistoryService.restore_conversation(db, conversation_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.commit()
    return {"ok": True}


@router.post("/conversation/{conversation_id}/plan")
def plan_conversation(
    conversation_id: str,
    req: PlanConversationRequest,
    db: Session = Depends(get_db),
):
    try:
        planned_dt = datetime.fromisoformat(req.planned_for)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid datetime format")

    convo = HistoryService.plan_conversation(db, conversation_id, planned_dt)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.commit()
    return {"ok": True}


class RenameConversationRequest(BaseModel):
    title: str


@router.post("/conversation/{conversation_id}/rename")
def rename_conversation(
    conversation_id: str,
    req: RenameConversationRequest,
    db: Session = Depends(get_db),
):
    title = (req.title or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")

    convo = HistoryService.update_conversation_title(db, conversation_id, title)
    if not convo:
        raise HTTPException(status_code=404, detail="Conversation not found")

    db.commit()
    return {"ok": True, "title": convo.title}