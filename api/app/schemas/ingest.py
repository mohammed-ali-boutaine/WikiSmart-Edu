from pydantic import BaseModel, HttpUrl
from typing import Literal, Optional, Dict


class WikiRequest(BaseModel):
    wiki_url: HttpUrl


class ExtractedTextResponse(BaseModel):
    source: Literal["wikipedia", "pdf"]
    title: Optional[str] = None
    filename: Optional[str] = None
    text: str
    sections: Optional[Dict[str, str]] = None