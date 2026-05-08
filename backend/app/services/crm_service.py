# app/services/crm_service.py

import uuid
from datetime import datetime

# In-memory CRM store (for demo purpose)
crm_storage = []


def create_lead_crm(lead_data):
    """
    Simulate sending lead data to CRM (HubSpot / Zoho style)
    """

    try:
        crm_id = "TVM-" + str(uuid.uuid4())[:8]

        crm_entry = {
            "crm_id": crm_id,
            "name": lead_data.get("name"),
            "phone": lead_data.get("phone"),
            "course": lead_data.get("course"),
            "mode": lead_data.get("mode"),
            "status": "new_lead",
            "created_at": datetime.utcnow().isoformat()
        }

        # Store in memory (simulate CRM DB)
        crm_storage.append(crm_entry)

        print("✅ CRM Lead Created:", crm_entry)

        return {
            "status": "success",
            "crm_id": crm_id,
            "message": "Lead successfully pushed to CRM"
        }

    except Exception as e:
        print("❌ CRM Error:", e)

        return {
            "status": "failed",
            "message": str(e)
        }


def get_all_crm_leads():
    """
    Get all CRM leads (for testing/demo)
    """
    return crm_storage


def get_crm_lead_by_id(crm_id):
    """
    Fetch single lead by CRM ID
    """
    for lead in crm_storage:
        if lead["crm_id"] == crm_id:
            return lead
    return None


def update_crm_status(crm_id, status):
    """
    Update lead status (like contacted, converted, etc.)
    """
    for lead in crm_storage:
        if lead["crm_id"] == crm_id:
            lead["status"] = status
            return {"status": "updated", "crm_id": crm_id}

    return {"status": "not_found"}