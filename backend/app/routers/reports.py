"""Reports Router for creating, viewing, and exporting research reports."""
from fastapi import APIRouter, Depends, HTTPException
from app.services.auth_service import get_current_user
from app.supabase_client import get_supabase
from app.schemas.auth import CurrentUser
from app.schemas.reports import SavedReportCreate, SavedReportOut

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("", response_model=SavedReportOut)
def save_report(
    payload: SavedReportCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Saves an analytical report to the user's research library."""
    client = get_supabase()
    res = client.table("saved_reports").insert({
        "user_id": current_user.id,
        "title": payload.title,
        "summary": payload.summary,
        "content": payload.content,
        "year_coverage": payload.year_coverage,
    }).execute()

    if not res.data:
        raise HTTPException(500, "Failed to save report.")
    return res.data[0]


@router.get("", response_model=list[SavedReportOut])
def list_reports(current_user: CurrentUser = Depends(get_current_user)):
    """Lists all saved reports for the authenticated user."""
    client = get_supabase()
    res = (
        client.table("saved_reports")
        .select("*")
        .eq("user_id", current_user.id)
        .order("created_at", desc=True)
        .execute()
    )
    return res.data or []


@router.get("/{report_id}", response_model=SavedReportOut)
def get_report(
    report_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Retrieves a single saved report by ID."""
    client = get_supabase()
    res = (
        client.table("saved_reports")
        .select("*")
        .eq("id", report_id)
        .eq("user_id", current_user.id)
        .execute()
    )
    if not res.data:
        raise HTTPException(404, "Report not found.")
    return res.data[0]


@router.delete("/{report_id}")
def delete_report(
    report_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Deletes a report from the user's library."""
    client = get_supabase()
    client.table("saved_reports").delete().eq("id", report_id).eq("user_id", current_user.id).execute()
    return {"deleted": report_id, "success": True}
