import streamlit as st
from transformers import pipeline
from datetime import datetime
from utils.helpers import get_wellness_recommendation

@st.cache_resource
def load_text_model():
    """Loads the RoBERTa model for emotion classification. Cached for performance."""
    return pipeline(task="text-classification", model="SamLowe/roberta-base-go_emotions", top_k=None)

classifier = load_text_model()
def analyze_text(text_input):
    """
    Analyzes text for mental health related emotions.
    Returns a list of dicts with 'label' and 'score'.
    """
    results = classifier(text_input)
    # results is a list of lists, take first list
    return results[0]

def render_text_page():
    st.header("📝 Text-Based Mental Health Analysis")
    st.write("Share your thoughts, feelings, or describe a dream. The AI will analyze the emotional undertones.")
    
    user_text = st.text_area("Enter your thoughts here...", height=150)
    
    if st.button("Analyze Text"):
        if user_text:
            with st.spinner("Analyzing emotional context..."):
                try:
                    start_time = datetime.now()
                    emotions = analyze_text(user_text)
                    end_time = datetime.now()
                    latency = (end_time - start_time).total_seconds()
                    
                    # Sort emotions by score
                    sorted_emotions = sorted(emotions, key=lambda x: x['score'], reverse=True)
                    top_emotion = sorted_emotions[0]
                    
                    st.success("Analysis Complete")
                    
                    # --- Performance Metrics ---
                    m1, m2 = st.columns(2)
                    m1.metric("Inference Latency", f"{latency:.3f}s", delta_color="inverse")
                    m2.metric("Model Confidence", f"{top_emotion['score']*100:.1f}%")
                    st.divider()
                    
                    # Display Top Emotion
                    st.subheader(f"Dominant Emotion: {top_emotion['label'].capitalize()}")
                    st.progress(top_emotion['score'])
                    
                    # Recommendation
                    rec = get_wellness_recommendation(top_emotion['label'])
                    st.info(f"💡 **Recommendation:** {rec}")
                    
                    # Detailed Breakdown
                    st.subheader("Detailed Emotional Profile")
                    
                    # Create columns for the top 5 emotions
                    cols = st.columns(2)
                    for i, emotion in enumerate(sorted_emotions[:6]):  # Top 6
                        with cols[i % 2]:
                            st.write(f"**{emotion['label'].capitalize()}**: {emotion['score']*100:.1f}%")
                            st.progress(emotion['score'])
                    
                    # Store Result
                    from modules.database import save_analysis
                    save_analysis(st.session_state['user_id'], "text", user_text[:50]+"...", 
                                  top_emotion['label'], str(sorted_emotions[:3]))
                    
                except Exception as e:
                    st.error(f"Error during analysis: {e}")
        else:
            st.warning("Please enter some text to analyze.")
