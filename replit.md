# LinguaPod Immersion

## Overview

LinguaPod Immersion is a language learning application that generates custom podcasts for learners. Users can specify a target language, difficulty level, topic, and podcast style (single speaker or conversation) to receive AI-generated audio content tailored to their learning needs. The application includes user authentication, podcast generation using OpenAI's GPT and TTS models, vocabulary extraction with translations, and persistent storage of user-generated content.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Framework**: Streamlit web application
- **Rationale**: Streamlit provides rapid development of interactive data applications with minimal frontend code, ideal for prototyping and internal tools
- **Session State Management**: Uses Streamlit's session state to maintain user authentication, generated content (audio, scripts), and podcast parameters across interactions
- **Pros**: Fast development, built-in interactivity, Python-native
- **Cons**: Limited customization compared to traditional web frameworks, server-side rendering only

### Backend Architecture

**Monolithic Python Application**: All logic contained in modular Python files
- **Module Separation**: 
  - `app.py`: Main application entry point and UI logic
  - `podcast_generator.py`: AI content generation (scripts and audio)
  - `vocabulary_utils.py`: Vocabulary extraction and translation
  - `audio_utils.py`: Audio file handling and naming
  - `db_utils.py`: Database operations and user management
- **Rationale**: Streamlit's architecture favors monolithic applications; module separation maintains code organization while keeping deployment simple
- **Pros**: Simple deployment model, clear separation of concerns
- **Cons**: Harder to scale horizontally, all components must scale together

### Authentication & Authorization

**Password-based Authentication**: bcrypt password hashing
- **Implementation**: Custom authentication using PostgreSQL user table with bcrypt-hashed passwords
- **Rationale**: Provides secure password storage without external dependencies; suitable for MVP and small-to-medium user bases
- **Session Management**: Streamlit session state maintains logged-in user information
- **Pros**: Simple implementation, no third-party auth service costs
- **Cons**: No built-in features like password reset, OAuth, or MFA; requires custom implementation for advanced features

### AI Content Generation

**OpenAI Integration**: GPT models for script generation, TTS for audio, vocabulary extraction
- **Models Used**:
  - Script generation: GPT-5 (latest model as of August 2025)
  - Audio generation: OpenAI TTS API with language-specific voice mappings
  - Vocabulary extraction: GPT-4o-mini for cost efficiency
- **Language Support**: 30+ languages with major dialect variations including:
  - English: US, UK, Australian
  - Spanish: Spain, Latin America, Mexico
  - French: France, Canadian
  - German: Germany, Austrian, Swiss
  - Portuguese: Brazil, Portugal
  - Dutch: Netherlands, Belgian
  - Chinese: Mandarin, Cantonese
  - Arabic: Modern Standard, Egyptian, Levantine
  - Plus 14 additional languages (Russian, Japanese, Korean, Hindi, Polish, Turkish, Swedish, Norwegian, Danish, Finnish, Greek, Thai, Vietnamese, Italian)
- **Dialect Implementation**: 
  - Script generation uses dialect-specific vocabulary, idioms, and expressions via prompt instructions
  - TTS uses base language voices (OpenAI TTS doesn't provide dialect-specific voices)
  - Helper function `get_base_language()` extracts base language from dialect strings for voice mapping
- **Voice Selection**: Predefined voice mappings for 22 base languages with single-speaker and conversation modes
- **Rationale**: OpenAI provides state-of-the-art language models with multilingual support; single vendor simplifies integration
- **Pros**: High-quality output, extensive language support with dialect variations, simple API
- **Cons**: API costs scale with usage, dependency on external service availability, TTS uses base language voices (not dialect-specific)

### Data Storage

**PostgreSQL Database**: Relational database for user and podcast data
- **Schema Design**:
  - `users` table: User authentication (email, password_hash, timestamps)
  - `podcasts` table: Generated podcast metadata (user_id, language, topic, difficulty, script, vocabulary, timestamps)
- **Connection Management**: psycopg2 library with RealDictCursor for dictionary-based result sets
- **Rationale**: PostgreSQL provides ACID compliance, JSON support for structured data (vocabulary), and is widely supported
- **Pros**: Reliable, supports complex queries, JSON fields for flexible schema
- **Cons**: Requires separate database hosting, connection pooling needed for high concurrency

### Content Processing Pipeline

**Podcast Generation Workflow**:
1. User submits podcast parameters (language, difficulty, topic, style, length)
2. GPT generates script based on parameters with word count targets (300/700/1200)
3. Script is converted to audio using OpenAI TTS with appropriate voices
4. Vocabulary is extracted from script with translations (5/8/12 words based on difficulty)
5. Podcast metadata, script, and vocabulary saved to database
6. Audio file available for streaming and download

**Rationale**: Sequential pipeline ensures each step completes before the next; vocabulary extraction happens post-generation to analyze actual content
**Pros**: Simple to understand and debug, clear error boundaries
**Cons**: Synchronous processing may cause delays for longer podcasts

## External Dependencies

### Third-Party Services

**OpenAI API**: 
- **Usage**: GPT models for text generation, TTS for audio synthesis
- **Configuration**: API key via environment variable `OPENAI_API_KEY`
- **Rate Limiting**: Not explicitly handled; relies on OpenAI's service limits

### Database

**PostgreSQL**:
- **Configuration**: Connection string via environment variable `DATABASE_URL`
- **Schema Management**: Manual schema creation (not evident in provided code; likely via SQL scripts)
- **Connection**: Direct connections via psycopg2 (no connection pooling visible)

### Python Libraries

**Core Dependencies**:
- `streamlit`: Web application framework
- `openai`: OpenAI API client
- `psycopg2`: PostgreSQL database adapter
- `bcrypt`: Password hashing
- Standard library: `os`, `io`, `datetime`, `json`, `time`, `typing`

**Missing Dependencies** (likely needed but not shown):
- Audio processing libraries (for handling MP3 files)
- Environment management (python-dotenv or similar)

### Configuration Management

**Environment Variables**:
- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API authentication
- **Rationale**: Environment variables keep secrets out of code and enable different configurations per deployment environment
- **Cons**: No validation or defaults shown in code; missing variables will cause runtime errors