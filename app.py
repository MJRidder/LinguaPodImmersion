import streamlit as st
import os
from podcast_generator import generate_podcast_script, generate_audio
from audio_utils import save_audio_file, get_audio_bytes
from db_utils import create_user, authenticate_user, save_podcast
from vocabulary_utils import extract_vocabulary, get_transcript_with_translations
import time

st.set_page_config(
    page_title="LinguaPod Immersion",
    page_icon="🎧",
    layout="centered"
)

if 'user' not in st.session_state:
    st.session_state.user = None
if 'generated_audio' not in st.session_state:
    st.session_state.generated_audio = None
if 'generated_script' not in st.session_state:
    st.session_state.generated_script = None
if 'audio_filename' not in st.session_state:
    st.session_state.audio_filename = None
if 'current_podcast_id' not in st.session_state:
    st.session_state.current_podcast_id = None
if 'podcast_params' not in st.session_state:
    st.session_state.podcast_params = {}
if 'vocabulary' not in st.session_state:
    st.session_state.vocabulary = []
if 'transcript_segments' not in st.session_state:
    st.session_state.transcript_segments = []

def show_auth_page():
    st.title("🎧 LinguaPod Immersion")
    st.markdown("Generate custom podcasts for language learning")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.subheader("Welcome Back")
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            login_button = st.form_submit_button("Login", use_container_width=True)
            
            if login_button:
                if not email or not password:
                    st.error("Please enter both email and password.")
                else:
                    user = authenticate_user(email, password)
                    if user:
                        st.session_state.user = user
                        st.success(f"Welcome back, {user['email']}!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")
    
    with tab2:
        st.subheader("Create an Account")
        with st.form("signup_form"):
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password")
            password_confirm = st.text_input("Confirm Password", type="password", key="signup_password_confirm")
            signup_button = st.form_submit_button("Sign Up", use_container_width=True)
            
            if signup_button:
                if not email or not password:
                    st.error("Please fill in all fields.")
                elif password != password_confirm:
                    st.error("Passwords do not match.")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters long.")
                else:
                    user = create_user(email, password)
                    if user:
                        st.session_state.user = user
                        st.success(f"Account created successfully! Welcome, {user['email']}!")
                        st.rerun()
                    else:
                        st.error("Email already exists. Please use a different email or login.")
    
    st.divider()
    st.info("💡 Create an account to save your podcast history, favorites, and playlists!")

def show_main_app():
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🎧 LinguaPod Immersion")
    with col2:
        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.generated_audio = None
            st.session_state.generated_script = None
            st.session_state.audio_filename = None
            st.session_state.current_podcast_id = None
            st.session_state.podcast_params = {}
            st.rerun()
    
    st.markdown(f"Welcome, **{st.session_state.user['email']}**")
    
    tabs = st.tabs(["Generate Podcast", "My Podcasts", "Favorites", "Playlists"])
    
    with tabs[0]:
        show_podcast_generator()
    
    with tabs[1]:
        show_podcast_history()
    
    with tabs[2]:
        show_favorites()
    
    with tabs[3]:
        show_playlists()

def show_podcast_generator():
    api_key = os.getenv("OPENAI_API_KEY")
    
    with st.form("podcast_form"):
        st.subheader("Configure Your Podcast")
        
        language = st.selectbox(
            "Select Language",
            options=[
                "English (US)", "English (UK)", "English (Australian)",
                "Spanish (Spain)", "Spanish (Latin America)", "Spanish (Mexico)",
                "French (France)", "French (Canadian)",
                "German (Germany)", "German (Austrian)", "German (Swiss)",
                "Italian",
                "Portuguese (Brazil)", "Portuguese (Portugal)",
                "Dutch (Netherlands)", "Dutch (Belgian)",
                "Russian", "Japanese",
                "Chinese (Mandarin)", "Chinese (Cantonese)",
                "Korean",
                "Arabic (Modern Standard)", "Arabic (Egyptian)", "Arabic (Levantine)",
                "Hindi", "Polish", "Turkish",
                "Swedish", "Norwegian", "Danish", "Finnish",
                "Greek", "Thai", "Vietnamese"
            ],
            help="Choose the language and dialect for your podcast"
        )
        
        difficulty = st.selectbox(
            "Select Difficulty Level",
            options=["Easy", "Medium", "Hard"],
            help="Choose the complexity level appropriate for your learning stage"
        )
        
        style = st.radio(
            "Podcast Style",
            options=["Single Narrator", "Two-Person Conversation"],
            help="Choose between a single narrator or a conversational format"
        )
        
        topic = st.text_input(
            "Topic",
            placeholder="e.g., Travel in Europe, Cooking, Technology",
            help="Enter the topic you want to learn about"
        )
        
        length = st.selectbox(
            "Podcast Length",
            options=["Short (2-3 minutes)", "Medium (5-7 minutes)", "Long (10-12 minutes)"],
            help="Choose how long you want the podcast to be"
        )
        
        submit_button = st.form_submit_button("Generate Podcast", use_container_width=True)

    if submit_button:
        if not api_key:
            st.error("⚠️ OPENAI_API_KEY environment variable is not set. Please configure it to generate podcasts.")
        elif not topic:
            st.error("Please enter a topic for your podcast.")
        else:
            st.session_state.generated_audio = None
            st.session_state.generated_script = None
            st.session_state.audio_filename = None
            st.session_state.current_podcast_id = None
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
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
                
                status_text.text("🎙️ Converting script to audio...")
                
                audio_data = generate_audio(
                    script=script,
                    language=language,
                    style=style
                )
                
                progress_bar.progress(80)
                
                status_text.text("💾 Saving podcast...")
                filename = save_audio_file(audio_data, language, topic)
                st.session_state.generated_audio = audio_data
                st.session_state.audio_filename = filename
                
                podcast_id = save_podcast(
                    user_id=st.session_state.user['id'],
                    language=language,
                    difficulty=difficulty,
                    style=style,
                    topic=topic,
                    length=length,
                    script=script,
                    audio_filename=filename
                )
                st.session_state.current_podcast_id = podcast_id
                st.session_state.podcast_params = {
                    'language': language,
                    'difficulty': difficulty,
                    'style': style,
                    'topic': topic,
                    'length': length
                }
                
                status_text.text("📚 Extracting vocabulary...")
                progress_bar.progress(90)
                
                vocabulary = extract_vocabulary(script, language, difficulty)
                st.session_state.vocabulary = vocabulary
                
                transcript_segments = get_transcript_with_translations(script, language, style)
                st.session_state.transcript_segments = transcript_segments
                
                progress_bar.progress(100)
                status_text.text("✅ Podcast generated successfully!")
                time.sleep(0.5)
                
                progress_bar.empty()
                status_text.empty()
                
                st.success("🎉 Your podcast is ready!")
                
            except Exception as e:
                progress_bar.empty()
                status_text.empty()
                st.error(f"❌ Error generating podcast: {str(e)}")
                st.stop()

    if st.session_state.generated_audio:
        st.divider()
        st.subheader("Your Generated Podcast")
        
        import base64
        audio_base64 = base64.b64encode(st.session_state.generated_audio).decode()
        
        speed_control = st.select_slider(
            "Playback Speed",
            options=[0.5, 0.75, 1.0, 1.25, 1.5, 2.0],
            value=1.0,
            format_func=lambda x: f"{x}x"
        )
        
        audio_html = f"""
        <audio id="podcast-player" controls style="width: 100%;">
            <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
            Your browser does not support the audio element.
        </audio>
        <script>
            var audio = document.getElementById('podcast-player');
            audio.playbackRate = {speed_control};
        </script>
        """
        st.components.v1.html(audio_html, height=60)
        
        audio_bytes = get_audio_bytes(st.session_state.generated_audio)
        st.download_button(
            label="📥 Download Podcast",
            data=audio_bytes,
            file_name=st.session_state.audio_filename,
            mime="audio/mp3",
            use_container_width=True
        )
        
        if st.session_state.vocabulary and len(st.session_state.vocabulary) > 0:
            with st.expander("📚 Key Vocabulary"):
                for vocab in st.session_state.vocabulary:
                    st.markdown(f"**{vocab.get('word', '')}** - {vocab.get('translation', '')}")
                    if vocab.get('context'):
                        st.caption(vocab.get('context'))
                    st.divider()
        
        if st.session_state.transcript_segments and len(st.session_state.transcript_segments) > 0:
            with st.expander("📝 Transcript with Translations"):
                params = st.session_state.podcast_params
                def get_base_language(lang):
                    return lang.split("(")[0].strip() if "(" in lang else lang
                
                if get_base_language(params.get('language', '')).lower() == 'english':
                    st.info("English podcasts don't require translation")
                    st.text_area(
                        "Transcript",
                        value=st.session_state.generated_script,
                        height=300,
                        disabled=True,
                        label_visibility="collapsed"
                    )
                else:
                    for segment in st.session_state.transcript_segments:
                        if segment.get('speaker'):
                            st.markdown(f"**{segment['speaker']}:**")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.markdown(f"*{params.get('language', '')}:*")
                            st.write(segment.get('original', ''))
                        with col2:
                            st.markdown("*English:*")
                            st.write(segment.get('translation', ''))
                        st.divider()
        
        elif st.session_state.generated_script:
            with st.expander("📄 View Podcast Script"):
                st.text_area(
                    "Script",
                    value=st.session_state.generated_script,
                    height=300,
                    disabled=True,
                    label_visibility="collapsed"
                )

def show_podcast_history():
    from db_utils import get_user_podcasts
    
    st.subheader("My Podcast History")
    
    podcasts = get_user_podcasts(st.session_state.user['id'])
    
    if not podcasts:
        st.info("You haven't generated any podcasts yet. Go to the 'Generate Podcast' tab to create your first one!")
    else:
        for podcast in podcasts:
            with st.expander(f"🎧 {podcast['topic']} ({podcast['language']}) - {podcast['created_at'].strftime('%Y-%m-%d %H:%M')}"):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**Language:** {podcast['language']}")
                    st.write(f"**Difficulty:** {podcast['difficulty']}")
                    st.write(f"**Style:** {podcast['style']}")
                    st.write(f"**Length:** {podcast['length']}")
                with col2:
                    if st.button("⭐ Add to Favorites", key=f"fav_{podcast['id']}"):
                        from db_utils import add_favorite, is_favorite
                        if is_favorite(st.session_state.user['id'], podcast['id']):
                            st.info("Already in favorites!")
                        else:
                            if add_favorite(st.session_state.user['id'], podcast['id']):
                                st.success("Added to favorites!")
                                st.rerun()

def show_favorites():
    from db_utils import get_user_favorites, remove_favorite
    
    st.subheader("My Favorite Podcasts")
    
    favorites = get_user_favorites(st.session_state.user['id'])
    
    if not favorites:
        st.info("You haven't added any favorites yet. Browse your podcast history to add some!")
    else:
        for podcast in favorites:
            with st.expander(f"⭐ {podcast['topic']} ({podcast['language']}) - {podcast['created_at'].strftime('%Y-%m-%d %H:%M')}"):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**Language:** {podcast['language']}")
                    st.write(f"**Difficulty:** {podcast['difficulty']}")
                    st.write(f"**Style:** {podcast['style']}")
                    st.write(f"**Length:** {podcast['length']}")
                with col2:
                    if st.button("❌ Remove", key=f"remove_fav_{podcast['id']}"):
                        if remove_favorite(st.session_state.user['id'], podcast['id']):
                            st.success("Removed from favorites!")
                            st.rerun()

def show_playlists():
    from db_utils import get_user_playlists, create_playlist, get_playlist_podcasts, delete_playlist, get_user_podcasts, add_to_playlist
    
    st.subheader("My Playlists")
    
    with st.form("create_playlist_form"):
        new_playlist_name = st.text_input("Create New Playlist", placeholder="Enter playlist name")
        create_button = st.form_submit_button("Create Playlist")
        
        if create_button and new_playlist_name:
            playlist_id = create_playlist(st.session_state.user['id'], new_playlist_name)
            st.success(f"Playlist '{new_playlist_name}' created!")
            st.rerun()
    
    playlists = get_user_playlists(st.session_state.user['id'])
    
    if not playlists:
        st.info("You haven't created any playlists yet. Create one above to organize your podcasts!")
    else:
        for playlist in playlists:
            with st.expander(f"📚 {playlist['name']} - Created {playlist['created_at'].strftime('%Y-%m-%d')}"):
                playlist_podcasts = get_playlist_podcasts(playlist['id'], st.session_state.user['id'])
                
                if playlist_podcasts:
                    st.write(f"**Podcasts in this playlist:** {len(playlist_podcasts)}")
                    for podcast in playlist_podcasts:
                        st.write(f"- {podcast['topic']} ({podcast['language']})")
                else:
                    st.info("This playlist is empty. Add podcasts from your history!")
                
                col1, col2 = st.columns(2)
                with col1:
                    user_podcasts = get_user_podcasts(st.session_state.user['id'], limit=10)
                    if user_podcasts:
                        podcast_options = {f"{p['topic']} ({p['language']})": p['id'] for p in user_podcasts}
                        selected_podcast = st.selectbox(
                            "Add podcast to playlist",
                            options=list(podcast_options.keys()),
                            key=f"select_podcast_{playlist['id']}"
                        )
                        if st.button("➕ Add to Playlist", key=f"add_to_playlist_{playlist['id']}"):
                            podcast_id = podcast_options[selected_podcast]
                            if add_to_playlist(playlist['id'], podcast_id, st.session_state.user['id']):
                                st.success("Added to playlist!")
                                st.rerun()
                            else:
                                st.error("Podcast already in playlist or error occurred.")
                
                with col2:
                    if st.button("🗑️ Delete Playlist", key=f"delete_playlist_{playlist['id']}"):
                        if delete_playlist(playlist['id'], st.session_state.user['id']):
                            st.success("Playlist deleted!")
                            st.rerun()

if st.session_state.user is None:
    show_auth_page()
else:
    show_main_app()

st.divider()
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 0.9em;'>
    LinguaPod Immersion - Learn languages through immersive podcasts
    </div>
    """,
    unsafe_allow_html=True
)
