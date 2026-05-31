from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
from app.config import REPORT_DIR

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/{filename}")
def download_report(filename: str):
    filepath = REPORT_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(
        str(filepath),
        media_type="application/pdf",
        filename=filename,
    )
