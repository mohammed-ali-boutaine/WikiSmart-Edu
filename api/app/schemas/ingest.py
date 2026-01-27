from pydantic import BaseModel, HttpUrl, Field
from typing import Literal, Optional, Dict


class WikiRequest(BaseModel):
    wiki_url: HttpUrl = Field(..., description="Valid Wikipedia URL (e.g., https://en.wikipedia.org/wiki/Article_Name)")


class ExtractedTextResponse(BaseModel):
    source: Literal["wikipedia", "pdf"] = Field(..., description="Source type: 'wikipedia' or 'pdf'")
    title: Optional[str] = Field(None, description="Article or document title")
    filename: Optional[str] = Field(None, description="Original filename for PDF sources")
    text: str = Field(..., min_length=1, description="Extracted text content")
    sections: Optional[Dict[str, str]] = Field(None, description="Text organized by sections (for Wikipedia)")