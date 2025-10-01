import os
from openai import OpenAI

# Initialize OpenAI client
# the newest OpenAI model is "gpt-5" which was released August 7, 2025.
# do not change this unless explicitly requested by the user
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

# Language-specific voice mappings for TTS
VOICE_MAPPING = {
    "German": {"single": "onyx", "conversation": ["alloy", "echo"]},
    "Dutch": {"single": "fable", "conversation": ["nova", "shimmer"]},
    "English": {"single": "onyx", "conversation": ["alloy", "echo"]}
}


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
    
    if style == "Single Narrator":
        system_prompt = f"""You are an expert language learning content creator. 
Create an engaging podcast script in {language} for {difficulty} level learners.

Requirements:
- Language: {language}
- Difficulty: {difficulty}
- Target word count: approximately {word_count} words
- Style: Single narrator monologue
- {difficulty_instructions}

The script should be educational, engaging, and appropriate for the difficulty level.
Write ONLY in {language}. Do not include any English explanations or translations.
Format the script as natural speech, not as a dialogue or with speaker labels."""

        user_prompt = f"Create a {difficulty} level podcast script about: {topic}"
        
    else:  # Two-Person Conversation
        system_prompt = f"""You are an expert language learning content creator.
Create an engaging podcast conversation in {language} for {difficulty} level learners.

Requirements:
- Language: {language}
- Difficulty: {difficulty}
- Target word count: approximately {word_count} words
- Style: Natural conversation between two people (Speaker A and Speaker B)
- {difficulty_instructions}

The conversation should be educational, engaging, and appropriate for the difficulty level.
Write ONLY in {language}. Do not include any English explanations or translations.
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
        language: The language of the script
        style: Single Narrator or Two-Person Conversation
        
    Returns:
        Audio data as bytes
    """
    try:
        if style == "Single Narrator":
            # Generate single narrator audio
            voice = VOICE_MAPPING[language]["single"]
            
            response = client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=script
            )
            
            return response.content
            
        else:  # Two-Person Conversation
            # Split script by speakers and generate separate audio segments
            voices = VOICE_MAPPING[language]["conversation"]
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
