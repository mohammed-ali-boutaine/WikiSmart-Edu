from fastapi import APIRouter, UploadFile, Form
from app.controllers import ingest_controller
from app.schemas.ingest import ExtractedTextResponse

router = APIRouter()


@router.post("/extract-text", response_model=ExtractedTextResponse)
async def extract_text(
    wiki_url: str | None = Form(None), 
    pdf_file: UploadFile | None = Form(None)
):
    return await ingest_controller.extract_text(wiki_url=wiki_url, pdf_file=pdf_file)