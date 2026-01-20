import json
import requests
from typing import Dict, List, Literal, Optional
from fastapi import HTTPException
from app.core.config import settings
import logging

# Set up logging
logger = logging.getLogger(__name__)

# Import AI provider SDKs
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("google-generativeai not installed. Gemini features will fall back to Ollama.")

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logger.warning("groq not installed. Groq features will fall back to Ollama.")


class AiService:
    def __init__(self):
        # Ollama settings (fallback)
        self.ollama_base_url = settings.OLLAMA_BASE_URL
        self.ollama_model = settings.OLLAMA_MODEL_NAME
        
        # Groq settings (for summarization)
        self.groq_api_key = settings.GROQ_API_KEY
        self.groq_model = settings.GROQ_MODEL_NAME
        self.groq_client = None
        if GROQ_AVAILABLE and self.groq_api_key:
            try:
                self.groq_client = Groq(api_key=self.groq_api_key)
            except Exception as e:
                logger.error(f"Failed to initialize Groq client: {e}")
        
        # Gemini settings (for quiz and translation)
        self.gemini_api_key = settings.GEMINI_API_KEY
        self.gemini_model = settings.GEMINI_MODEL_NAME
        if GEMINI_AVAILABLE and self.gemini_api_key:
            try:
                genai.configure(api_key=self.gemini_api_key)
            except Exception as e:
                logger.error(f"Failed to configure Gemini: {e}")
        
        self.timeout = settings.AI_TIMEOUT

    def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API to generate text"""
        try:
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.ollama_model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")
        except requests.exceptions.RequestException as e:
            raise HTTPException(
                status_code=500,
                detail=f"Ollama API error: {str(e)}. Make sure Ollama is running at {self.ollama_base_url}"
            )
    
    def _call_groq(self, prompt: str) -> str:
        """Call Groq API to generate text"""
        try:
            if not self.groq_client:
                raise Exception("Groq client not initialized")
            
            chat_completion = self.groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=self.groq_model,
                temperature=0.5,
                max_tokens=2048,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise Exception(f"Groq error: {str(e)}")
    
    def _call_gemini(self, prompt: str) -> str:
        """Call Gemini API to generate text"""
        try:
            if not GEMINI_AVAILABLE or not self.gemini_api_key:
                raise Exception("Gemini not configured")
            
            model = genai.GenerativeModel(self.gemini_model)
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise Exception(f"Gemini error: {str(e)}")

    def generate_summary(self, content: str, length: Literal["short", "medium"] = "medium") -> str:
        """Generate a summary using Groq (primary) or Ollama (fallback)"""
        length_instructions = {
            "short": "in 3-5 sentences",
            "medium": "in 8-12 sentences"
        }
        
        prompt = f"""Please provide a {length} summary of the following text {length_instructions.get(length, "")}.
Focus on the main ideas and key points.

Text to summarize:
{content[:4000]}

Summary:"""
        
        # Try Groq first
        if self.groq_client:
            try:
                logger.info("Using Groq for summarization")
                summary = self._call_groq(prompt)
                return summary.strip()
            except Exception as e:
                logger.warning(f"Groq failed, falling back to Ollama: {e}")
        
        # Fallback to Ollama
        logger.info("Using Ollama for summarization")
        summary = self._call_ollama(prompt)
        return summary.strip()

    def translate_text(self, content: str, target_language: str) -> str:
        """Translate content using Gemini (primary) or Ollama (fallback)"""
        language_names = {
            "FR": "French",
            "EN": "English",
            "AR": "Arabic",
            "ES": "Spanish",
            "DE": "German",
            "IT": "Italian",
            "PT": "Portuguese",
            "RU": "Russian",
            "ZH": "Chinese",
            "JA": "Japanese"
        }
        
        target_lang_name = language_names.get(target_language, target_language)
        
        prompt = f"""Translate the following text to {target_lang_name}.
Maintain the original meaning and context.

Text to translate:
{content[:4000]}

Translation in {target_lang_name}:"""
        
        # Try Gemini first
        if GEMINI_AVAILABLE and self.gemini_api_key:
            try:
                logger.info("Using Gemini for translation")
                translation = self._call_gemini(prompt)
                return translation.strip()
            except Exception as e:
                logger.warning(f"Gemini failed, falling back to Ollama: {e}")
        
        # Fallback to Ollama
        logger.info("Using Ollama for translation")
        translation = self._call_ollama(prompt)
        return translation.strip()

    def generate_quiz(self, content: str, num_mcq: int = 5, num_open: int = 3) -> Dict:
        """Generate quiz questions using Gemini (primary) or Ollama (fallback)"""
        
        # Generate MCQ
        mcq_prompt = f"""Based on the following text, generate exactly {num_mcq} multiple choice questions.
For each question, provide 4 options where only ONE is correct.

Return ONLY a valid JSON array with this exact format:
[
  {{
    "question": "question text",
    "options": [
      {{"option": "A", "text": "option text", "is_correct": true}},
      {{"option": "B", "text": "option text", "is_correct": false}},
      {{"option": "C", "text": "option text", "is_correct": false}},
      {{"option": "D", "text": "option text", "is_correct": false}}
    ]
  }}
]

Text:
{content[:3000]}

JSON:"""
        
        # Generate Open Questions
        open_prompt = f"""Based on the following text, generate exactly {num_open} open-ended questions.
For each question, provide a sample answer.

Return ONLY a valid JSON array with this exact format:
[
  {{
    "question": "question text",
    "sample_answer": "detailed answer"
  }}
]

Text:
{content[:3000]}

JSON:"""
        
        try:
            # Try Gemini first
            if GEMINI_AVAILABLE and self.gemini_api_key:
                try:
                    logger.info("Using Gemini for quiz generation")
                    mcq_response = self._call_gemini(mcq_prompt)
                    open_response = self._call_gemini(open_prompt)
                except Exception as e:
                    logger.warning(f"Gemini failed, falling back to Ollama: {e}")
                    logger.info("Using Ollama for quiz generation")
                    mcq_response = self._call_ollama(mcq_prompt)
                    open_response = self._call_ollama(open_prompt)
            else:
                # Use Ollama directly
                logger.info("Using Ollama for quiz generation")
                mcq_response = self._call_ollama(mcq_prompt)
                open_response = self._call_ollama(open_prompt)
            
            # Parse JSON responses
            mcq_data = self._extract_json(mcq_response)
            open_data = self._extract_json(open_response)
            
            # Format the response
            mcq_questions = []
            for q in mcq_data[:num_mcq]:
                options = []
                correct_answer = ""
                for opt in q.get("options", []):
                    options.append({
                        "option": opt.get("text", ""),
                        "is_correct": opt.get("is_correct", False)
                    })
                    if opt.get("is_correct"):
                        correct_answer = opt.get("text", "")
                
                mcq_questions.append({
                    "question": q.get("question", ""),
                    "options": options,
                    "correct_answer": correct_answer
                })
            
            open_questions = [
                {
                    "question": q.get("question", ""),
                    "sample_answer": q.get("sample_answer", "")
                }
                for q in open_data[:num_open]
            ]
            
            return {
                "multiple_choice_questions": mcq_questions,
                "open_questions": open_questions
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Quiz generation error: {str(e)}"
            )

    def _extract_json(self, text: str) -> List[Dict]:
        """Extract JSON from text response"""
        try:
            # Try to find JSON in the response
            start = text.find('[')
            end = text.rfind(']') + 1
            if start != -1 and end > start:
                json_str = text[start:end]
                return json.loads(json_str)
            else:
                # Try parsing the whole text
                return json.loads(text)
        except json.JSONDecodeError:
            # Return empty list if parsing fails
            return []