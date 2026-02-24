# Your-Life-As-A-Constellation
# Constellation Engine

**Constellation Engine** is a Python-based Personal Knowledge Management (PKM) and Data Science visualization tool. It transforms your flat directory of markdown notes, journals, and text files into an interactive, physics-driven universe of connected thoughts.

Instead of organizing files in rigid folders, Constellation Engine uses Natural Language Processing (NLP) to read your notes, understand their meaning, and organically link them together into a 3D-like web.

## Features

* **Smart Semantic Linking:** Uses TF-IDF Vectorization and K-Nearest Neighbors (KNN) to connect notes based on shared vocabulary and conceptual weight, eliminating "floating islands" of isolated thoughts.
* **Sentiment Heatmap:** Analyzes the emotional tone of your writing using VADER. Notes glow **Green** (Positive), **Red** (Negative), or **Grey** (Neutral), with custom generative audio chimes when you hover over them.
* **Theme Extraction & Convex Hulls:** Automatically tags notes into categories (e.g., Cinema, Mental Health, Productivity) and draws glowing, dynamic bounding boxes around topic clusters.
* **Bridge Detection:** Uses *Betweenness Centrality* to identify "Cross-Disciplinary Bridges"—unique notes that connect two completely different areas of your life (represented as glowing Stars).
* **The Reading Room:** Click on any star to slide open a sleek, frosted-glass reading pane displaying your full text without ever leaving the graph.
* **Cinematic Tour & Time Travel:** Sit back and let the engine fly your camera through your thoughts in chronological order, or scrub through your history using the Auto-Play Timeline slider.

---

## Installation & Basic Usage

1. Clone this repository.
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
3. Point the engine at any folder containing .txt or .md files!

Basic Command:
constellation --notes-dir path/to/my/notes
(This processes your notes, builds the dataframes, and generates a self-contained constellation.html file that opens in your browser).

The 4 Physics Modes
You can fundamentally change the mathematical rules of how your notes connect by passing the --mode flag in your terminal. Each mode alters the topology of your universe:

1. The Standard Web (--mode thread)
Command: constellation --mode thread

How it works: This is the default setting. It weaves a continuous "thread" through your thoughts, ensuring every note connects to its K-nearest neighbors.

Best for: Getting a complete, unified, and perfectly connected overview of how your entire life or project interconnects.

2. The Archipelagos (--mode islands)
Command: constellation --mode islands

How it works: It artificially raises the cosine similarity threshold. Notes are strictly forbidden from connecting unless they share a massive amount of conceptual overlap.

Best for: Creating distinct, separated clusters (islands) of thought. Use this if you want to see your "Work" notes physically separated from your "Hobbies" notes.

3. The Minimalist (--mode whisper)
Command: constellation --mode whisper

How it works: It cuts the maximum allowed connections per node in half. Instead of a dense web, each note is only allowed to connect to its 1 or 2 absolute closest relatives.

Best for: A very clean, calm, and sparse visual. Highly recommended if you are processing hundreds or thousands of notes and want to avoid the visual "spaghetti" effect.

4. The Core Structure (--mode gravity)
Command: constellation --mode gravity

How it works: It increases the connection allowance, but pairs it with an adaptive threshold based on the average "pull" of a node. Highly influential anchor notes pull in more weak connections than normal notes.

Best for: Highlighting your "anchor" thoughts—identifying the central, heavy ideas that subtly influence everything else you write.

**The User Interface**
Once your constellation.html generates, you have access to a floating control panel inside your browser:

**Search Ideas:** Instantly dims the universe, highlighting only the notes (and their internal text) that match your search query.

**Time Travel (Auto-Play):** Press ▶ to watch your universe physically grow. Notes will pop into existence in the exact chronological order you wrote them.

**Cinematic Tour:** Takes control of your camera, automatically zooming in and flying you from note to note through the network while playing generative audio feedback.

**Deep Focus:** Click on any node to instantly hide the rest of the universe, isolating only that specific thought and its direct neighbors. Click the background to bring the universe back.

**Skeleton Gravity:** A toggle that hides weak, secondary edges, forcing the physics engine to contract and reveal the true "core skeleton" of your network.

**Under the Hood (Tech Stack)**
- NLP & Math: scikit-learn (TF-IDF Vectorizer, Cosine Similarity)

- Graph Theory: networkx (Degree Centrality for node sizing, Betweenness Centrality for Bridge detection)

- Sentiment Analysis: vaderSentiment (Tuned for high sensitivity)

- Visualization: pyvis (ForceAtlas2 physics solver) + Custom Vanilla JS/HTML injection for the UI overlay and Web Audio API synthesizer.

Enjoy exploring your living constellation!
