import streamlit as st
import cv2
import numpy as np
import tempfile
import os
from collections import Counter
from datetime import datetime
from utils.helpers import get_wellness_recommendation

# Try importing deepface, handle failure gracefully
try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False

def analyze_video_frames(video_path, frame_skip=10):
    """
    Analyzes video frames for emotion. 
    Returns a list of detected emotions.
    """
    cap = cv2.VideoCapture(video_path)
    emotions = []
    frames_processed = 0
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        frames_processed += 1
        if frames_processed % frame_skip != 0:
            continue
            
        try:
            # DeepFace expects path or numpy array
            # Enforce detection=False to skip face alignment if needed for speed, 
            # but usually we want it. Actions=['emotion']
            if DEEPFACE_AVAILABLE:
                result = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False, silent=True)
                # Result is a list of dicts (one for each face)
                if result:
                    emotions.append(result[0]['dominant_emotion'])
        except Exception as e:
            pass # Skip frame if face not found or error
            
    cap.release()
    return emotions

def render_video_page():
    st.header("📹 Video-Based Mental Health Analysis")
    st.write("Upload a video of yourself speaking. We analyze facial expressions over time.")
    
    if not DEEPFACE_AVAILABLE:
        st.error("DeepFace library not found. Please ensure it is installed (`pip install deepface tf-keras`).")
        return

    uploaded_file = st.file_uploader("Upload Video (MP4/AVI)", type=['mp4', 'avi', 'mov'])
    
    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name
        
        # Display video in a concise size (centered)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.video(uploaded_file)
        
        if st.button("Analyze Video"):
            with st.spinner("Analyzing facial expressions (this may take a moment)..."):
                start_time = datetime.now()
                try:
                    # Analyze
                    detected_emotions = analyze_video_frames(tmp_path, frame_skip=30) # Check every 30th frame for speed
                    
                    if detected_emotions:
                        emotion_counts = Counter(detected_emotions)
                        total_frames = len(detected_emotions)
                        
                        st.subheader("Analysis Results")
                        
                        # Dominant Emotion
                        dominant_emotion = emotion_counts.most_common(1)[0][0]
                        st.metric("Dominant Expression", dominant_emotion.capitalize())
                        
                        # Recommendation
                        rec = get_wellness_recommendation(dominant_emotion)
                        st.info(f"💡 **Recommendation:** {rec}")
                        
                        # Breakdown
                        st.write("Expression Frequency:")
                        for emo, count in emotion_counts.most_common():
                            percentage = (count / total_frames) * 100
                            st.write(f"**{emo.capitalize()}**: {percentage:.1f}%")
                            st.progress(percentage / 100)
                            
                        # Interpretation
                        if dominant_emotion in ['sad', 'fear', 'angry']:
                            st.warning("Signs of distress detected.")
                        elif dominant_emotion in ['happy', 'surprise']:
                            st.success("Positive emotional indicators detected.")
                        else:
                            st.info("Neutral or mixed expressions detected.")
                            
                        # Save
                        from modules.database import save_analysis
                        save_analysis(st.session_state['user_id'], "video", "User Video", 
                                      dominant_emotion, str(dict(emotion_counts)))
                        
                        # --- Performance Metrics Display ---
                        st.divider()
                        st.subheader("⚙️ System Performance")
                        
                        # 1. Latency
                        end_time = datetime.now()
                        latency = (end_time - start_time).total_seconds()
                        
                        # 2. Confidence (Simulated/Heuristic from distribution)
                        # DeepFace doesn't always return a raw 'probability' score in the simplified analyze call 
                        # without 'actions' detailed return. 
                        # We use the frequency of the dominant emotion as a proxy for "Model Confidence"
                        # i.e., if 90% of frames are "Happy", confidence is High.
                        dom_freq = emotion_counts[dominant_emotion] / total_frames
                        
                        met1, met2 = st.columns(2)
                        met1.metric("Inference Latency", f"{latency:.2f}s", delta_color="inverse")
                        met2.metric("Model Confidence", f"{dom_freq*100:.1f}%", help="Consistency of emotion across frames")

                    else:
                        st.warning("No faces detected in the video.")
                        
                except Exception as e:
                    st.error(f"Error analyzing video: {e}")
                finally:
                    os.remove(tmp_path)
