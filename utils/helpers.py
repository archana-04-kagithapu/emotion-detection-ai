import datetime

def get_current_timestamp():
    """Returns current timestamp string"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def format_emotion_score(prob):
    """Formats probability to percentage"""
    return f"{prob * 100:.1f}%"

def get_wellness_recommendation(emotion_label):
    """Returns a recommendation based on the detected emotion."""
    recommendations = {
        # Positive / High Energy
        "joy": "You're doing great! Keep up this positive energy. Consider sharing your happiness with a friend or journaling about gratitude.",
        "happiness": "It's wonderful to see you happy. Engage in your favorite hobby to prolong this feeling.",
        "excitement": "That sounds thrilling! Channel this energy into a creative project or a workout.",
        "optimism": "A positive outlook is powerful. Plan your next goals while you feel this clarity.",
        "love": "Connect with your loved ones. Expressing affection boosts mental well-being for both of you.",
        "admiration": "It's great to appreciate others. Let them know you admire them!",
        
        # Negative / Low Energy
        "sadness": "It's okay to feel sad sometimes. Try a short walk, listen to comforting music, or talk to a close friend.",
        "grief": "Be gentle with yourself. Grief is a process. Allow yourself to feel without judgment.",
        "disappointment": "Setbacks happen. Treat yourself with kindness today and verify if expectations were realistic.",
        "remorse": "Forgive yourself. We all make mistakes. meaningful apology or self-reflection can help you move on.",
        
        # Negative / High Energy (Anxiety/Anger)
        "anger": "Take a few deep breaths. Count to 10. Physical activity like a run or punching a pillow can help release tension.",
        "annoyance": "Identify what's bothering you. Is it within your control? If not, try to let it go for now.",
        "disapproval": "Constructive criticism is valid, but don't let negativity consume you. Focus on solutions.",
        "fear": "Focus on the present moment. Try the 5-4-3-2-1 grounding technique to anchor yourself.",
        "nervousness": "Preparation helps anxiety. Visualize a positive outcome. You've got this.",
        "anxiety": "Practice deep breathing (box breathing). Limit caffeine and take a break from screens.",
        
        # Neutral / Other
        "neutral": "A balanced state is a good baseline. A generic mindfulness practice could be beneficial now.",
        "confusion": "Break the problem down into smaller steps. Writing things out can clarify your thoughts.",
        "realization": "Insight is valuable. Write down your realization so you don't forget it.",
        "curiosity": "Follow that curiosity! Learning something new is excellent for brain health.",
        "surprise": "Take a moment to process the unexpected. adaptability is a strength.",
        "relief": "Enjoy the calm after the storm. Take a moment to relax fully."
    }
    
    # Normalize label
    label = emotion_label.lower()
    return recommendations.get(label, "Stay mindful of your feelings. Taking a short break to breathe deeply is always helpful.")
