import streamlit as st
import librosa
import numpy as np
import speech_recognition as sr
import plotly.graph_objects as go
from modules.text_analysis import analyze_text
import tempfile
import os
import soundfile as sf
from datetime import datetime
from utils.helpers import get_wellness_recommendation

def extract_acoustic_features(file_path):
    """
    Extracts acoustic features using Librosa.
    Returns clarity (spectral contrast), energy (rms), and pitch variability.
    """
    y, sr_rate = librosa.load(file_path, duration=30) # Limit to 30s for performance
    
    # Energy (RMS)
    rms = librosa.feature.rms(y=y)
    energy_score = float(np.mean(rms))
    
    # Spectral Centroid (Brightness/Clarity)
    cent = librosa.feature.spectral_centroid(y=y, sr=sr_rate)
    brightness_score = float(np.mean(cent))
    
    # Pitch / Harmonic
    y_harmonic, y_percussive = librosa.effects.hpss(y)
    
    return {
        "energy": energy_score,
        "brightness": brightness_score,
        "harmonic_component": np.mean(y_harmonic)
    }

def transcribe_audio(file_path):
    """Transcribes audio using SpeechRecognition."""
    r = sr.Recognizer()
    with sr.AudioFile(file_path) as source:
        audio_data = r.record(source)
        try:
            return r.recognize_google(audio_data)
        except sr.UnknownValueError:
            return None
        except sr.RequestError:
            return "API Unavailable"

def render_audio_page():
    st.header("🎤 Audio-Based Mental Health Analysis")
    st.write("Upload an audio recording of your voice. We analyze both *what* you say and *how* you say it.")
    
    uploaded_file = st.file_uploader("Upload Audio (WAV/MP3)", type=['wav', 'mp3'])
    
    if uploaded_file is not None:
        try:
            # 1. Save uploaded file to temp
            with tempfile.NamedTemporaryFile(delete=False, suffix=".upload") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                upload_path = tmp_file.name
            
            st.audio(uploaded_file)
            
            if st.button("Analyze Audio"):
                with st.spinner("Processing Audio Signal..."):
                    start_time = datetime.now()
                    # Convert to WAV for SpeechRecognition compatibility
                    # Librosa can load mp3 (via audioread/ffmpeg usually)
                    # We write it back as a clean WAV
                    try:
                        y, s_rate = librosa.load(upload_path, sr=16000)
                        
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as wav_file:
                            sf.write(wav_file.name, y, s_rate)
                            wav_path = wav_file.name
                            
                    except Exception as conversion_error:
                        st.error(f"Error converting audio: {conversion_error}")
                        # Fallback: try raw path if conversion fails (might work if already wav)
                        wav_path = upload_path

                    # 1. Acoustic Analysis (can use original or wav)
                    features = extract_acoustic_features(wav_path)
                    
                    # 2. Transcription & Text Analysis (NEEDS wav)
                    transcript = transcribe_audio(wav_path)
                    
                    
                    # --- 3. LOGIC & CALCULATION PHASE (No UI here) ---
                    final_results = {}
                    
                    if transcript and transcript != "API Unavailable":
                        raw_emotions = analyze_text(transcript)
                        if raw_emotions:
                             # --- Grouping Logic ---
                            emotion_map = {
                                'joy': 'Happy', 'excitement': 'Happy', 'amusement': 'Happy', 'optimism': 'Happy',
                                'sadness': 'Sad', 'grief': 'Sad', 'remorse': 'Sad', 'disappointment': 'Sad',
                                'anger': 'Angry', 'annoyance': 'Angry', 'disapproval': 'Angry',
                                'fear': 'Fear', 'nervousness': 'Fear', 'anxiety': 'Fear',
                                'surprise': 'Surprise', 'confusion': 'Surprise', 'curiosity': 'Surprise',
                                'love': 'Love', 'admiration': 'Love', 'caring': 'Love',
                                'neutral': 'Neutral', 'realization': 'Neutral', 'relief': 'Happy', 'pride': 'Happy'
                            }
                            
                            grouped_scores = {}
                            for emo in raw_emotions:
                                core_label = emotion_map.get(emo['label'], 'Neutral')
                                grouped_scores[core_label] = grouped_scores.get(core_label, 0.0) + emo['score']
                            
                            # --- Tone Correction ---
                            voice_energy = features['energy']
                            if voice_energy > 0.08: # High Energy
                                for k in ['Angry', 'Happy', 'Fear']:
                                    if k in grouped_scores: grouped_scores[k] *= 1.3
                                for k in ['Neutral', 'Sad']:
                                    if k in grouped_scores: grouped_scores[k] *= 0.7
                            elif voice_energy < 0.03: # Low Energy
                                 for k in ['Sad', 'Neutral']:
                                    if k in grouped_scores: grouped_scores[k] *= 1.3
                                 for k in ['Angry', 'Happy']:
                                    if k in grouped_scores: grouped_scores[k] *= 0.7
                            
                            # Normalize
                            total_score = sum(grouped_scores.values())
                            for k in grouped_scores:
                                grouped_scores[k] /= total_score
                                
                            sorted_grouped = sorted(grouped_scores.items(), key=lambda x: x[1], reverse=True)
                            
                            final_results['dominant_label'] = sorted_grouped[0][0]
                            final_results['dominant_score'] = sorted_grouped[0][1]
                            final_results['distribution'] = sorted_grouped
                        else:
                            final_results = None
                            
                    # --- FALLBACK: Acoustic Analysis Only (if Text Failed) ---
                    if not final_results:
                         st.warning("Transcription failed or unclear. Using purely acoustic analysis.")
                         voice_energy = features['energy']
                         # Heuristic Logic
                         fallback_scores = {'Happy': 0.1, 'Sad': 0.1, 'Angry': 0.1, 'Fear': 0.1, 'Neutral': 0.4, 'Surprise': 0.1, 'Love': 0.1}
                         
                         if voice_energy > 0.10: # Very High
                             fallback_scores['Angry'] = 0.5
                             fallback_scores['Happy'] = 0.3
                             fallback_scores['Neutral'] = 0.05
                         elif voice_energy > 0.06: # High
                             fallback_scores['Happy'] = 0.4
                             fallback_scores['Surprise'] = 0.3
                             fallback_scores['Neutral'] = 0.1
                         elif voice_energy < 0.02: # Very Low
                             fallback_scores['Sad'] = 0.6
                             fallback_scores['Fear'] = 0.2
                             fallback_scores['Neutral'] = 0.1
                         else: # Moderate/Low
                             fallback_scores['Neutral'] = 0.6
                             fallback_scores['Sad'] = 0.2
                             
                         # Sort
                         sorted_fallback = sorted(fallback_scores.items(), key=lambda x: x[1], reverse=True)
                         final_results = {
                             'dominant_label': sorted_fallback[0][0],
                             'dominant_score': sorted_fallback[0][1],
                             'distribution': sorted_fallback
                         }
                        
                    # --- Performance Metrics Calculation ---
                    end_time = datetime.now()
                    latency = (end_time - start_time).total_seconds()
                    
                    
                    # --- 4. RENDERING PHASE (Strict Top-to-Bottom) ---
                    st.success("Analysis Complete")
                    
                    # R1: Metrics
                    m1, m2 = st.columns(2)
                    m1.metric("Inference Latency", f"{latency:.3f}s", delta_color="inverse")
                    
                    if final_results:
                        m2.metric("Model Confidence", f"{final_results['dominant_score']*100:.1f}%")
                        st.divider()
                        
                        # R2: Dominant Emotion
                        dom_label = final_results['dominant_label']
                        dom_score = final_results['dominant_score']
                        
                        st.subheader(f"Dominant Emotion: {dom_label}")
                        st.progress(dom_score)
                        
                        # R3: Recommendation
                        rec_key_map = {'Happy': 'joy', 'Sad': 'sadness', 'Angry': 'anger', 'Fear': 'fear', 'Surprise': 'surprise', 'Love': 'love', 'Neutral': 'neutral'}
                        rec = get_wellness_recommendation(rec_key_map.get(dom_label, 'neutral'))
                        st.info(f"💡 **Recommendation:** {rec}")
                        
                        # R4: Detailed Profile (Grid)
                        st.subheader("Detailed Emotional Profile")
                        cols = st.columns(2)
                        for i, (label, score) in enumerate(final_results['distribution']):
                            if score > 0.02: # Threshold > 2% to reduce clutter
                                with cols[i % 2]:
                                    st.write(f"**{label}**: {score*100:.1f}%")
                                    st.progress(score)
                                    
                        # Status Message
                        if dom_label in ['Sad', 'Fear', 'Angry']:
                             st.warning("Signs of distress detected.")
                        elif dom_label in ['Happy', 'Love']:
                             st.success("Positive emotional indicators detected.")
                        else:
                             st.info("Neutral or mixed expressions detected.")

                    else:
                        m2.metric("Model Confidence", "0.0%")
                        st.divider()
                        st.warning("Could not determine emotion (Transcription failed or Audio too short).")
                        
                    
                    # Database Save
                    summary_text = ""
                    if final_results:
                        summary_text += f"Content: {final_results['dominant_label']} ({final_results['dominant_score']:.2f}). "
                    summary_text += f"Energy: {features['energy']:.3f}"
                    
                    from modules.database import save_analysis
                    save_analysis(st.session_state['user_id'], "audio", "Audio File", summary_text, str(features))
                    
                    # Acoustic Detail (Bottom)
                    with st.expander("View Acoustic Details"):
                        st.write(f"**Voice Energy**: {features['energy']:.3f}")
                        st.write(f"**Pitch Stability**: {features['brightness']:.1f} Hz")
                        if transcript:
                            st.caption(f"**Transcript**: {transcript}")
                        
                    st.success("Analysis saved to history.")
                    
                    # Cleanup wav if it's different
                    if wav_path != upload_path:
                        os.remove(wav_path)
 
            # Cleanup original upload
            os.remove(upload_path)
            
        except Exception as e:
            st.error(f"Error processing audio: {e}")
