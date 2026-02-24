Constellation Engine

Constellation Engine turns your flat directory of markdown notes and text files into an interactive, physics-driven universe. It reads your writing, understands the meaning, and organically links your thoughts together.

**The Highlights**
- Smart Linking: No more floating islands. Notes automatically connect to their closest conceptual neighbors using NLP.
- Theme Galaxies: Automatically groups notes by topic (like Cinema, Mental Health, or Tech) and draws glowing bounds around them.
- Bridge Detection: Highlights "Cross-Disciplinary Bridges" — those rare thoughts that connect two totally unrelated areas of your life.
- The Reading Room: Click a star, slide open a frosted-glass pane, and read your actual notes without leaving the universe.
- Cinematic Tour: Grab some popcorn. The engine will literally fly your camera through your thoughts chronologically, complete with generative, sentiment-driven audio.

**Installation**
git clone <your-repo-url>
cd Your-Life-As-A-Constellation
pip install -r requirements.txt


Run it:
constellation --notes-dir path/to/my/notes
(This crunches the math and generates a self-contained constellation.html file that opens right in your browser).

___________________________________________________________________________________________________________
**The 4 Physics Modes**
Change the laws of physics in your universe by passing the --mode flag.

- thread (Default): The big picture. Weaves a continuous, perfectly connected web.
- islands: High standards. Notes only connect if they share massive conceptual overlap. Keeps your "Work" and "Hobbies" galaxies miles apart.
- whisper: The minimalist approach. Halves the connection count to prevent the dreaded visual spaghetti when processing thousands of notes.
- gravity: Heavy thoughts pull hard. Allows highly influential "anchor" notes to bend the network around them.
___________________________________________________________________________________________________________
**The HUD**
Once your universe generates, use the floating control panel to navigate:

- Search: Dims the universe to spotlight exactly what you're looking for.
- Time Travel: Hit play and watch your network physically expand in the exact order you wrote it.
- Deep Focus: Click any node to banish the rest of the universe and isolate a single train of thought. Click the background to bring it all back.
- Skeleton Gravity: Strip away weak, secondary connections to reveal the true structural backbone of your mind.
___________________________________________________________________________________________________________
Under the Hood
- Brain: scikit-learn (TF-IDF, KNN) & vaderSentiment
- Skeleton: networkx 
- Skin: pyvis & Custom Vanilla JS/HTML
