import os
from openai import OpenAI
from typing import List, Dict, Any
import json

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

def get_base_language(language_with_dialect: str) -> str:
    """Extract base language from language with dialect."""
    if "(" in language_with_dialect:
        return language_with_dialect.split("(")[0].strip()
    return language_with_dialect

def extract_vocabulary(script: str, language: str, difficulty: str) -> List[Dict[str, str]]:
    """
    Extract key vocabulary from the podcast script with translations.
    
    Args:
        script: The podcast script text
        language: The language of the script (may include dialect)
        difficulty: The difficulty level
        
    Returns:
        List of vocabulary items with word, translation, and context
    """
    base_lang = get_base_language(language)
    
    if not OPENAI_API_KEY or base_lang.lower() == "english":
        return []
    
    try:
        num_words = 5 if difficulty.lower() == "easy" else (8 if difficulty.lower() == "medium" else 12)
        
        system_prompt = f"""You are a language learning assistant. Extract {num_words} key vocabulary words 
from the provided {base_lang} text that are most important for learners to understand.

For each word, provide:
1. The word in {base_lang}
2. English translation
3. A brief context or example from the text

Return ONLY a valid JSON array of objects with keys: "word", "translation", "context"."""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Extract key vocabulary from this {base_lang} text:\n\n{script}"}
            ],
            max_tokens=1000
        )
        
        result = response.choices[0].message.content
        if not result:
            return []
        result = result.strip()
        
        try:
            if result.startswith('['):
                vocabulary = json.loads(result)
            else:
                result = result.strip('`').strip()
                if result.startswith('json'):
                    result = result[4:].strip()
                parsed = json.loads(result)
                if isinstance(parsed, dict) and 'vocabulary' in parsed:
                    vocabulary = parsed['vocabulary']
                elif isinstance(parsed, list):
                    vocabulary = parsed
                else:
                    vocabulary = []
            
            return vocabulary if isinstance(vocabulary, list) else []
            
        except json.JSONDecodeError:
            return []
        
    except Exception as e:
        print(f"Error extracting vocabulary: {str(e)}")
        return []


def get_transcript_with_translations(script: str, language: str, style: str) -> List[Dict[str, str]]:
    """
    Parse the script into segments with translations.
    
    Args:
        script: The podcast script text
        language: The language of the script (may include dialect)
        style: Single Narrator or Two-Person Conversation
        
    Returns:
        List of transcript segments with original text and translation
    """
    base_lang = get_base_language(language)
    
    if not OPENAI_API_KEY or base_lang.lower() == "english":
        return []
    
    try:
        if style == "Two-Person Conversation":
            lines = script.split('\n')
            segments = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                if line.startswith("Speaker A:") or line.startswith("Speaker B:"):
                    speaker = "Speaker A" if line.startswith("Speaker A:") else "Speaker B"
                    text = line.replace(f"{speaker}:", "").strip()
                    segments.append({
                        "speaker": speaker,
                        "original": text,
                        "translation": ""
                    })
                else:
                    segments.append({
                        "speaker": "",
                        "original": line,
                        "translation": ""
                    })
            
            for segment in segments:
                if segment["original"]:
                    segment["translation"] = translate_text(segment["original"], language)
            
            return segments
        
        else:
            paragraphs = [p.strip() for p in script.split('\n\n') if p.strip()]
            segments = []
            
            for para in paragraphs:
                translation = translate_text(para, language)
                segments.append({
                    "speaker": "",
                    "original": para,
                    "translation": translation
                })
            
            return segments
            
    except Exception as e:
        print(f"Error getting transcript with translations: {str(e)}")
        return []


def translate_text(text: str, source_language: str) -> str:
    """
    Translate text from source language to English.
    
    Args:
        text: The text to translate
        source_language: The source language (may include dialect)
        
    Returns:
        Translated text in English
    """
    base_lang = get_base_language(source_language)
    
    if not OPENAI_API_KEY or base_lang.lower() == "english":
        return text
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": f"Translate the following {base_lang} text to English. Provide only the translation, no explanations."},
                {"role": "user", "content": text}
            ],
            max_tokens=500
        )
        
        translation = response.choices[0].message.content
        if translation:
            translation = translation.strip()
        return translation if translation else text
        
    except Exception as e:
        print(f"Error translating text: {str(e)}")
        return text
