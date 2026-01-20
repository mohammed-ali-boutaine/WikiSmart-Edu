import wikipedia
import requests
import tempfile
import os
import re
from typing import Dict, List
from urllib.parse import urlparse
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


def parse_wikipedia_url(wiki_url: str) -> str:

    parsed_url = urlparse(wiki_url)
    path = parsed_url.path
    
    # extract the article , format : /wiki/Article_Name
    if "/wiki/" in path:
        article_id = path.split("/wiki/")[-1]
    else:
        article_id = path.strip("/")
    
    title = article_id.replace("_", " ")
    
    return title


def preprocess_wikipedia_sections(content: str) -> Dict[str, str]:
    sections = {}
    
    # pattern
    section_pattern = r'===\s*(.+?)\s*==='
    

    parts = re.split(section_pattern, content)
    
    # introcution section
    if parts[0].strip():
        sections["Introduction"] = parts[0].strip()
    
    # sections
    for i in range(1, len(parts), 2):
        if i + 1 < len(parts):
            section_name = parts[i].strip()
            section_content = parts[i + 1].strip()
            if section_content:
                sections[section_name] = section_content
    
    return sections


async def extract_from_wikipedia(wiki_url: str) -> Dict[str, any]:
   
    try:
        title = parse_wikipedia_url(wiki_url)
        
        page = wikipedia.page(title, auto_suggest=False)
        
        sections = preprocess_wikipedia_sections(page.content)
        
        return {
            "source": "wikipedia",
            "title": page.title,
            "text": page.content,
            "sections": sections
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


async def extract_from_pdf(pdf_file: UploadFile) -> Dict[str, any]:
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
        
        sections = preprocess_wikipedia_sections(text)
        
        return {
            "source": "pdf",
            "filename": pdf_file.filename,
            "text": text,
            "sections": sections if sections else None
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
