import wikipedia
import requests
import tempfile
import os
from typing import Dict
from dotenv import load_dotenv
from fastapi import UploadFile, HTTPException
from langchain_community.document_loaders import PyPDFLoader

load_dotenv()

CONTACT_EMAIL = os.getenv("CONTACT_EMAIL")

if not CONTACT_EMAIL:
    raise RuntimeError("CONTACT_EMAIL is not set in .env")

# wiki config
session = requests.Session()
session.headers.update({
    "User-Agent": f"MyWikiProject/1.0 (contact: {CONTACT_EMAIL})"
})
wikipedia.set_lang("en")
wikipedia.requests = session


async def extract_from_wikipedia(wiki_url: str) -> Dict[str, str]:

    try:
        title = wiki_url.split("/wiki/")[-1].replace("_", " ")
        page = wikipedia.page(title, auto_suggest=False)
        
        return {
            "source": "wikipedia",
            "title": page.title,
            "text": page.content
        }
    except wikipedia.exceptions.DisambiguationError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Disambiguation error: {str(e.options[:5])}"
        )
    except wikipedia.exceptions.PageError:
        raise HTTPException(
            status_code=404,
            detail=f"Wikipedia page not found for title: {title}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Wikipedia extraction failed: {str(e)}"
        )


async def extract_from_pdf(pdf_file: UploadFile) -> Dict[str, str]:
    """Extract text content from a PDF file."""
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            content = await pdf_file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        loader = PyPDFLoader(tmp_path)
        documents = loader.load()
        text = "\n".join([doc.page_content for doc in documents])
        
        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="PDF appears to be empty or contains no extractable text"
            )
        
        return {
            "source": "pdf",
            "filename": pdf_file.filename,
            "text": text
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PDF extraction failed: {str(e)}"
        )
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass
