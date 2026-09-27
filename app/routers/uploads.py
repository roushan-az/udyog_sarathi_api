import os
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.deps import get_current_company
from app.models.company import Company

router = APIRouter(prefix="/uploads", tags=["Uploads"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf", ".doc", ".docx"}


@router.post("")
async def upload_file(file: UploadFile = File(...), company: Company = Depends(get_current_company)):
    """Used by every 'फोटो / PDF / Document अपलोड करें' field (max 10 MB per the screen notes)."""
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="केवल फोटो, PDF या Document फाइल स्वीकार्य है।")

    contents = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(status_code=400, detail=f"फाइल का आकार अधिकतम {settings.MAX_UPLOAD_MB} MB होना चाहिए।")

    company_dir = os.path.join(settings.UPLOAD_DIR, str(company.id))
    os.makedirs(company_dir, exist_ok=True)

    filename = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(company_dir, filename)
    with open(path, "wb") as f:
        f.write(contents)

    return {"url": f"/api/uploads/{company.id}/{filename}", "filename": file.filename, "size": len(contents)}


@router.get("/{company_id}/{filename}")
def get_upload(company_id: int, filename: str):
    path = os.path.join(settings.UPLOAD_DIR, str(company_id), filename)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="फाइल नहीं मिली।")
    return FileResponse(path)
