import os
from openai import OpenAI

# Initialize OpenAI client
# the newest OpenAI model is "gpt-5" which was released August 7, 2025.
# do not change this unless explicitly requested by the user
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

# Base voice mappings for languages
VOICE_MAPPING = {
    "English": {"single": "onyx", "conversation": ["alloy", "echo"]},
    "Spanish": {"single": "nova", "conversation": ["alloy", "shimmer"]},
    "French": {"single": "shimmer", "conversation": ["nova", "fable"]},
    "German": {"single": "onyx", "conversation": ["alloy", "echo"]},
    "Italian": {"single": "fable", "conversation": ["alloy", "echo"]},
    "Portuguese": {"single": "nova", "conversation": ["shimmer", "onyx"]},
    "Dutch": {"single": "fable", "conversation": ["nova", "shimmer"]},
    "Russian": {"single": "onyx", "conversation": ["echo", "fable"]},
    "Japanese": {"single": "shimmer", "conversation": ["nova", "alloy"]},
    "Chinese": {"single": "alloy", "conversation": ["nova", "shimmer"]},
    "Korean": {"single": "echo", "conversation": ["alloy", "fable"]},
    "Arabic": {"single": "fable", "conversation": ["shimmer", "nova"]},
    "Hindi": {"single": "shimmer", "conversation": ["echo", "nova"]},
    "Polish": {"single": "echo", "conversation": ["onyx", "alloy"]},
    "Turkish": {"single": "nova", "conversation": ["fable", "shimmer"]},
    "Swedish": {"single": "alloy", "conversation": ["echo", "nova"]},
    "Norwegian": {"single": "shimmer", "conversation": ["fable", "echo"]},
    "Danish": {"single": "fable", "conversation": ["onyx", "alloy"]},
    "Finnish": {"single": "echo", "conversation": ["nova", "shimmer"]},
    "Greek": {"single": "nova", "conversation": ["alloy", "fable"]},
    "Thai": {"single": "alloy", "conversation": ["shimmer", "onyx"]},
    "Vietnamese": {"single": "nova", "conversation": ["fable", "echo"]}
}

def get_base_language(language_with_dialect: str) -> str:
    """Extract base language from language with dialect."""
    if "(" in language_with_dialect:
        return language_with_dialect.split("(")[0].strip()
    return language_with_dialect


def get_word_count_target(length: str) -> int:
    """Convert length selection to approximate word count."""
    if "Short" in length:
        return 300
    elif "Medium" in length:
        return 700
    else:  # Long
        return 1200


def get_difficulty_instructions(difficulty: str) -> str:
    """Get language complexity instructions based on difficulty level."""
    if difficulty == "easy":
        return (
            "Use simple vocabulary and short sentences. "
            "Avoid complex grammar structures. "
            "Repeat key concepts. "
            "Use present tense primarily."
        )
    elif difficulty == "medium":
        return (
            "Use intermediate vocabulary with some advanced words. "
            "Mix simple and compound sentences. "
            "Include some idiomatic expressions. "
            "Use various tenses appropriately."
        )
    else:  # hard
        return (
            "Use advanced vocabulary and complex sentence structures. "
            "Include idioms, phrasal verbs, and nuanced expressions. "
            "Use a wide range of grammatical structures. "
            "Discuss abstract concepts."
        )


def generate_podcast_script(
    language: str,
    difficulty: str,
    style: str,
    topic: str,
    length: str
) -> str:
    """
    Generate a podcast script using OpenAI GPT-5.
    
    Args:
        language: Target language (German, Dutch, English)
        difficulty: Difficulty level (easy, medium, hard)
        style: Single Narrator or Two-Person Conversation
        topic: The topic to discuss
        length: Length category
        
    Returns:
        Generated script as a string
    """
    word_count = get_word_count_target(length)
    difficulty_instructions = get_difficulty_instructions(difficulty)
    
    base_lang = get_base_language(language)
    dialect_instruction = ""
    if "(" in language:
        dialect_instruction = f"\n- IMPORTANT: Use {language} vocabulary, spelling, idioms, and expressions specifically. Avoid mixing dialects."
    
    if style == "Single Narrator":
        system_prompt = f"""You are an expert language learning content creator. 
Create an engaging podcast script in {base_lang} for {difficulty} level learners.

Requirements:
- Language: {base_lang}{dialect_instruction}
- Difficulty: {difficulty}
- Target word count: approximately {word_count} words
- Style: Single narrator monologue
- {difficulty_instructions}

The script should be educational, engaging, and appropriate for the difficulty level.
Write ONLY in {base_lang}. Do not include any English explanations or translations.
Format the script as natural speech, not as a dialogue or with speaker labels."""

        user_prompt = f"Create a {difficulty} level podcast script about: {topic}"
        
    else:  # Two-Person Conversation
        system_prompt = f"""You are an expert language learning content creator.
Create an engaging podcast conversation in {base_lang} for {difficulty} level learners.

Requirements:
- Language: {base_lang}{dialect_instruction}
- Difficulty: {difficulty}
- Target word count: approximately {word_count} words
- Style: Natural conversation between two people (Speaker A and Speaker B)
- {difficulty_instructions}

The conversation should be educational, engaging, and appropriate for the difficulty level.
Write ONLY in {base_lang}. Do not include any English explanations or translations.
Format as a dialogue with clear speaker labels (Speaker A: and Speaker B:)."""

        user_prompt = f"Create a {difficulty} level conversational podcast about: {topic}"
    
    try:
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=3000
        )
        
        script = response.choices[0].message.content
        if script:
            script = script.strip()
        return script if script else ""
        
    except Exception as e:
        raise Exception(f"Failed to generate podcast script: {str(e)}")


def generate_audio(script: str, language: str, style: str) -> bytes:
    """
    Convert script to audio using OpenAI TTS.
    
    Args:
        script: The text script to convert
        language: The language of the script (may include dialect)
        style: Single Narrator or Two-Person Conversation
        
    Returns:
        Audio data as bytes
    """
    try:
        base_lang = get_base_language(language)
        
        if base_lang not in VOICE_MAPPING:
            base_lang = "English"
        
        if style == "Single Narrator":
            # Generate single narrator audio
            voice = VOICE_MAPPING[base_lang]["single"]
            
            response = client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=script
            )
            
            return response.content
            
        else:  # Two-Person Conversation
            # Split script by speakers and generate separate audio segments
            voices = VOICE_MAPPING[base_lang]["conversation"]
            lines = script.split('\n')
            
            audio_segments = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # Determine speaker and extract text
                if line.startswith("Speaker A:"):
                    text = line.replace("Speaker A:", "").strip()
                    voice = voices[0]
                elif line.startswith("Speaker B:"):
                    text = line.replace("Speaker B:", "").strip()
                    voice = voices[1]
                else:
                    # If no speaker label, use first voice
                    text = line
                    voice = voices[0]
                
                if text:
                    response = client.audio.speech.create(
                        model="tts-1",
                        voice=voice,
                        input=text
                    )
                    audio_segments.append(response.content)
            
            # Combine audio segments
            # For simplicity, we'll concatenate the raw audio data
            # This works for MP3 format
            combined_audio = b''.join(audio_segments)
            return combined_audio
            
    except Exception as e:
        raise Exception(f"Failed to generate audio: {str(e)}")
