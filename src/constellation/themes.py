from collections import defaultdict
import re

THEMES = {
    # --- Media & Hobbies ---
    "Cinema & TV": {"movie", "cinema", "film", "watched", "scene", "theater", "acting", "netflix", "director", "screenplay", "show", "television", "episode"},
    "Audio & Music": {"music", "song", "soundtrack", "melody", "playlist", "spotify", "album", "lyrics", "listen", "rhythm", "concert", "band", "podcast"},
    "Reading & Books": {"book", "read", "reading", "novel", "author", "chapter", "literature", "poem", "poetry", "article", "page", "story"},
    "Gaming": {"game", "gaming", "play", "player", "console", "pc", "boardgame", "videogame", "multiplayer", "level"},
    
    # --- Internal World & Emotions ---
    "Mental Health": {"noise", "overwhelmed", "anxious", "burnout", "stress", "tired", "exhausted", "pressure", "anxiety", "panic", "therapy", "breathe"},
    "Joy & Gratitude": {"happy", "beautiful", "smile", "glad", "joy", "grateful", "wonderful", "good", "amazing", "blessed", "laugh", "excited", "delight"},
    "Melancholy & Grief": {"sad", "depressed", "nostalgic", "melancholic", "low", "rough", "memories", "past", "lonely", "grief", "loss", "miss", "cry", "hurt"},
    "Deep Thought": {"philosophy", "existence", "meaning", "why", "consciousness", "life", "universe", "soul", "mind", "truth", "reality", "think", "thought"},
    
    # --- Action & Life ---
    "Productivity & Work": {"structure", "discipline", "order", "control", "routine", "habit", "focus", "goal", "work", "task", "office", "career", "meeting", "project", "deadline"},
    "Creativity & Art": {"art", "write", "painting", "create", "idea", "sketch", "design", "inspiration", "draw", "color", "canvas", "project", "make"},
    "Nature & Outdoors": {"park", "sunny", "weather", "outside", "nature", "walk", "trees", "sun", "hike", "forest", "rain", "sky", "mountain", "ocean", "beach", "wind"},
    "Health & Fitness": {"workout", "gym", "run", "running", "exercise", "health", "body", "muscle", "sleep", "rest", "diet", "water", "yoga", "stretch"},
    "Food & Culinary": {"food", "eat", "eating", "cook", "cooking", "meal", "dinner", "lunch", "breakfast", "coffee", "tea", "restaurant", "kitchen", "recipe", "taste"},
    "Travel & Adventure": {"travel", "trip", "journey", "explore", "city", "country", "flight", "drive", "road", "vacation", "hotel", "tour", "visit"},
    
    # --- People & Society ---
    "Relationships & Love": {"love", "partner", "intimate", "date", "relationship", "kiss", "hug", "heart", "together", "couple", "romance"},
    "Social & Friends": {"friends", "people", "connection", "talk", "family", "group", "party", "conversation", "hangout", "meet", "community"},
    
    # --- Practicalities ---
    "Tech & Code": {"code", "programming", "software", "computer", "tech", "app", "internet", "bug", "developer", "data", "screen", "keyboard"},
    "Finance & Money": {"money", "buy", "spend", "cost", "price", "budget", "finance", "pay", "bank", "expensive", "cheap", "save", "invest"}
}

STOPWORDS = {
    "sometimes", "like", "when", "very", "really", "just", "much",
    "the", "and", "but", "with", "this", "that", "then", "there",
    "would", "could", "should", "from", "about", "thing", "things",
    "example", "examples", "test", "testing", "dummy", "note", "notes",
    "today", "yesterday", "tomorrow", "went", "got", "did", "was", "were",
    "have", "had", "been", "are", "because", "something", "anything",
    "nothing", "everything", "always", "never", "their", "them", "they",
    "what", "which", "where", "who", "how", "some", "more", "most",
    "also", "well", "even", "only", "than", "into", "onto", "upon"
}

def tokenize(text: str):
    words = re.findall(r"\b[a-z]{3,}\b", text.lower()) 
    return [w for w in words if w not in STOPWORDS]

def assign_theme(text: str):
    tokens = tokenize(text)
    if not tokens:
        return "Observation"

    scores = defaultdict(int)

    for theme, keywords in THEMES.items():
        for token in tokens:
            if token in keywords:
                scores[theme] += 1
            elif any(token.startswith(k) or k.startswith(token) for k in keywords if len(k) > 3):
                scores[theme] += 0.5

    if scores:
        return max(scores, key=scores.get)

    word_freq = defaultdict(int)
    for t in tokens:
        if len(t) > 5: 
            word_freq[t] += 1
    
    if word_freq:
        top_word = max(word_freq, key=word_freq.get)
        return top_word.capitalize()

    return "Observation"