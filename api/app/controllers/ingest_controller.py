from fastapi import UploadFile, HTTPException
from app.services import ingest_service
from app.schemas.ingest import ExtractedTextResponse


async def extract_text(
    wiki_url: str | None = None, 
    pdf_file: UploadFile | None = None
) -> ExtractedTextResponse:
    
    
    if not wiki_url and not pdf_file:
        raise HTTPException(
            status_code=400,
            detail="Provide either a Wikipedia URL or a PDF file."
        )
    
    if wiki_url and pdf_file:
        raise HTTPException(
            status_code=400,
            detail="Provide only one input at a time."
        )
    
    if wiki_url:
        result = await ingest_service.extract_from_wikipedia(wiki_url)
        return ExtractedTextResponse(**result)
    
    if pdf_file:
        result = await ingest_service.extract_from_pdf(pdf_file)
        return ExtractedTextResponse(**result)
