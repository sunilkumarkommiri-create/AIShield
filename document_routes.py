from plan_guard import consume_usage
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from pypdf import PdfReader
from io import BytesIO

from database import get_db
from auth import get_current_user
from models import User
from security_routes import ScanRequest, scan_content


router = APIRouter(
    prefix="/documents",
    tags=["Document Security"]
)

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_PAGES = 30


@router.post("/scan")
def scan_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    content = file.file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF must be smaller than 5 MB."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    consume_usage(db, user, "pdf")
    try:

        reader = PdfReader(BytesIO(content))

        if reader.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Encrypted PDFs are not supported."
            )

        if len(reader.pages) > MAX_PAGES:
            raise HTTPException(
                status_code=400,
                detail="Maximum 30 pages allowed."
            )

        extracted_text = ""

        for page in reader.pages:

            extracted_text += (page.extract_text() or "") + "\n"

            if len(extracted_text) > 20000:
                raise HTTPException(
                    status_code=400,
                    detail="Document text exceeds the scan limit."
                )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read PDF."
        )

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in PDF."
        )

    security = scan_content(
        ScanRequest(text=extracted_text),
        db=db,
        user=user
    )

    return {
        "status": "Scan completed",
        "pages_scanned": len(reader.pages),
        "characters_scanned": len(extracted_text),
        "sent_to_ai": False,
        "security": security
    }