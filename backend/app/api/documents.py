import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.enums import UserRole
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.document import Document
from app.models.personnel import Personnel
from app.models.user import User
from app.schemas.document import DocumentOut

router = APIRouter(prefix="/api/personnel", tags=["Documents"])


@router.get("/{personnel_id}/documents", response_model=list[DocumentOut])
async def list_docs(
    personnel_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[DocumentOut]:
    res = await db.execute(
        select(Document)
        .where(Document.personnel_id == personnel_id)
        .order_by(Document.uploaded_at.desc())
    )
    return [DocumentOut.model_validate(d) for d in res.scalars().all()]


@router.post("/{personnel_id}/documents", response_model=DocumentOut, status_code=201)
async def upload_doc(
    personnel_id: int,
    file: UploadFile = File(...),
    title: str = Form(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> DocumentOut:
    person = await db.get(Personnel, personnel_id)
    if not person:
        raise HTTPException(404, "Особу не знайдено")

    upload_dir = Path(settings.UPLOAD_DIR) / str(personnel_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    suffix = Path(file.filename or "").suffix
    fname = f"{uuid.uuid4().hex}{suffix}"
    fpath = upload_dir / fname

    content = await file.read()
    with open(fpath, "wb") as fh:
        fh.write(content)

    doc = Document(
        personnel_id=personnel_id,
        title=title,
        file_path=str(fpath),
        file_size=len(content),
        mime_type=file.content_type,
        uploaded_by_id=user.id,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return DocumentOut.model_validate(doc)


@router.get("/{personnel_id}/documents/{did}/download")
async def download_doc(
    personnel_id: int,
    did: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    doc = await db.get(Document, did)
    if not doc or doc.personnel_id != personnel_id:
        raise HTTPException(404, "Документ не знайдено")
    if not os.path.exists(doc.file_path):
        raise HTTPException(404, "Файл відсутній на диску")
    return FileResponse(doc.file_path, media_type=doc.mime_type or "application/octet-stream",
                        filename=doc.title)


@router.delete("/{personnel_id}/documents/{did}", status_code=204)
async def delete_doc(
    personnel_id: int,
    did: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> None:
    doc = await db.get(Document, did)
    if not doc or doc.personnel_id != personnel_id:
        raise HTTPException(404, "Документ не знайдено")
    try:
        if os.path.exists(doc.file_path):
            os.remove(doc.file_path)
    except OSError:
        pass
    await db.delete(doc)
    await db.commit()
