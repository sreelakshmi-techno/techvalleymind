from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.lead import Lead
from app.services.crm_service import get_all_crm_leads

router = APIRouter(tags=["Admin"])


@router.get("/admin/leads")
def view_leads(db: Session = Depends(get_db)):

    leads = db.query(Lead).order_by(
        Lead.id.desc()
    ).all()

    data = []

    for item in leads:
        data.append({
            "id": item.id,
            "name": item.name,
            "phone": item.phone,
            "course": item.course,
            "mode": item.mode,
            "created_at": item.created_at
        })

    return {
        "status": "success",
        "total_leads": len(data),
        "data": data
    }


# ==========================================
# DELETE LEAD
# ==========================================
@router.delete("/admin/lead/{lead_id}")
def delete_lead(lead_id: int, db: Session = Depends(get_db)):

    lead = db.query(Lead).filter(
        Lead.id == lead_id
    ).first()

    if not lead:
        return {
            "status": "error",
            "message": "Lead not found"
        }

    db.delete(lead)
    db.commit()

    return {
        "status": "success",
        "message": "Lead deleted"
    }


@router.get("/admin/crm-leads")
def crm_leads():
    return get_all_crm_leads()