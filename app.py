import streamlit as st
import os
from podcast_generator import generate_podcast_script, generate_audio
from audio_utils import save_audio_file, get_audio_bytes
import time

# Page configuration
st.set_page_config(
    page_title="LinguaPod Immersion",
    page_icon="🎧",
    layout="centered"
)

# Initialize session state
if 'generated_audio' not in st.session_state:
    st.session_state.generated_audio = None
if 'generated_script' not in st.session_state:
    st.session_state.generated_script = None
if 'audio_filename' not in st.session_state:
    st.session_state.audio_filename = None

# App header
st.title("🎧 LinguaPod Immersion")
st.markdown("Generate custom podcasts for language learning")

# Check for API key
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    st.error("⚠️ OPENAI_API_KEY environment variable is not set. Please configure it to use this application.")
    st.stop()

# Main form for podcast generation
with st.form("podcast_form"):
    st.subheader("Configure Your Podcast")
    
    # Language selection
    language = st.selectbox(
        "Select Language",
        options=["German", "Dutch", "English"],
        help="Choose the language for your podcast"
    )
    
    # Difficulty level
    difficulty = st.selectbox(
        "Select Difficulty Level",
        options=["Easy", "Medium", "Hard"],
        help="Choose the complexity level appropriate for your learning stage"
    )
    
    # Podcast style
    style = st.radio(
        "Podcast Style",
        options=["Single Narrator", "Two-Person Conversation"],
        help="Choose between a single narrator or a conversational format"
    )
    
    # Topic input
    topic = st.text_input(
        "Topic",
        placeholder="e.g., Travel in Europe, Cooking, Technology",
        help="Enter the topic you want to learn about"
    )
    
    # Length selection
    length = st.selectbox(
        "Podcast Length",
        options=["Short (2-3 minutes)", "Medium (5-7 minutes)", "Long (10-12 minutes)"],
        help="Choose how long you want the podcast to be"
    )
    
    # Submit button
    submit_button = st.form_submit_button("Generate Podcast", use_container_width=True)

# Handle form submission
if submit_button:
    if not topic:
        st.error("Please enter a topic for your podcast.")
    else:
        # Clear previous results
        st.session_state.generated_audio = None
        st.session_state.generated_script = None
        st.session_state.audio_filename = None
        
        # Show progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Step 1: Generate script
            status_text.text("📝 Generating podcast script...")
            progress_bar.progress(20)
            
            script = generate_podcast_script(
                language=language,
                difficulty=difficulty.lower(),
                style=style,
                topic=topic,
                length=length
            )
            
            st.session_state.generated_script = script
            progress_bar.progress(50)
            
            # Step 2: Generate audio
            status_text.text("🎙️ Converting script to audio...")
            
            audio_data = generate_audio(
                script=script,
                language=language,
                style=style
            )
            
            progress_bar.progress(80)
            
            # Step 3: Save audio file
            status_text.text("💾 Finalizing audio file...")
            filename = save_audio_file(audio_data, language, topic)
            st.session_state.generated_audio = audio_data
            st.session_state.audio_filename = filename
            
            progress_bar.progress(100)
            status_text.text("✅ Podcast generated successfully!")
            time.sleep(0.5)
            
            # Clear progress indicators
            progress_bar.empty()
            status_text.empty()
            
            st.success("🎉 Your podcast is ready!")
            
        except Exception as e:
            progress_bar.empty()
            status_text.empty()
            st.error(f"❌ Error generating podcast: {str(e)}")
            st.stop()

# Display results if available
if st.session_state.generated_audio:
    st.divider()
    st.subheader("Your Generated Podcast")
    
    # Audio player
    st.audio(st.session_state.generated_audio, format='audio/mp3')
    
    # Download button
    audio_bytes = get_audio_bytes(st.session_state.generated_audio)
    st.download_button(
        label="📥 Download Podcast",
        data=audio_bytes,
        file_name=st.session_state.audio_filename,
        mime="audio/mp3",
        use_container_width=True
    )
    
    # Show script in expander
    if st.session_state.generated_script:
        with st.expander("📄 View Podcast Script"):
            st.text_area(
                "Script",
                value=st.session_state.generated_script,
                height=300,
                disabled=True,
                label_visibility="collapsed"
            )

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 0.9em;'>
    LinguaPod Immersion - Learn languages through immersive podcasts
    </div>
    """,
    unsafe_allow_html=True
)
