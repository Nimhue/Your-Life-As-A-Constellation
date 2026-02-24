from __future__ import annotations
import networkx as nx
import pandas as pd
from pathlib import Path
from pyvis.network import Network
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import datetime
import time
import re
import json
from collections import Counter

from .io import Note
from .text import clean_text
from .themes import assign_theme
from .sentiment import get_sentiment

def _scale(value: float, in_min: float, in_max: float, out_min: float, out_max: float) -> float:
    if in_max <= in_min:
        return (out_min + out_max) / 2
    return out_min + (value - in_min) * (out_max - out_min) / (in_max - in_min)

def get_insightful_quote(text: str) -> str:
    sentences = re.split(r'(?<=[.!?]) +|\n+', text.strip())
    best_sentence = ""
    max_weight = -1
    heavy_words = {"feel", "think", "love", "hate", "always", "never", "because", 
                   "realize", "wonder", "why", "beautiful", "terrible", "hard", 
                   "easy", "important", "meaning", "wish", "hope", "fear", "people"}
    
    for s in sentences:
        s_clean = s.strip()
        if len(s_clean) < 15:
            continue
        words = set(re.findall(r'\b\w+\b', s_clean.lower()))
        weight = len(words) + (len(words.intersection(heavy_words)) * 10)
        if weight > max_weight:
            max_weight = weight
            best_sentence = s_clean
            
    if not best_sentence:
        best_sentence = text[:120] + "..." if len(text) > 120 else text
    if len(best_sentence) > 150:
        return best_sentence[:147] + "..."
    return best_sentence

def extract_top_tags(text: str, top_n: int = 3) -> list[str]:
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    stopwords = {"that", "this", "with", "from", "your", "have", "just", "they", "will", "what", "when", "about", "like"}
    filtered_words = [w for w in words if w not in stopwords]
    most_common = Counter(filtered_words).most_common(top_n)
    return [word for word, count in most_common]

def parse_robust_date(filename: str, text: str, fallback_ts: float) -> tuple[str, int]:
    match = re.search(r'\d{4}-\d{2}-\d{2}', filename)
    if not match:
        match = re.search(r'\d{4}-\d{2}-\d{2}', text[:250])
    
    if match:
        date_str = match.group()
        try:
            dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
            return date_str, int(time.mktime(dt.timetuple()) * 1000)
        except ValueError:
            pass
            
    dt = datetime.datetime.fromtimestamp(fallback_ts)
    return dt.strftime("%Y-%m-%d"), int(fallback_ts * 1000)

def build_graph(
    notes: list[Note],
    mode: str = "thread",
    min_similarity: float = 0.15,
    max_edges_per_node: int = 4,
) -> tuple[nx.Graph, pd.DataFrame, pd.DataFrame]:
    
    # --- TERMINAL MODE LOGIC ---
    mode = mode.lower().strip()
    if mode == "islands":
        min_similarity += 0.10  
    elif mode == "whisper":
        max_edges_per_node = max(1, max_edges_per_node // 2) 
    elif mode == "gravity":
        max_edges_per_node += 2 
    # ---------------------------

    texts = [clean_text(n.text) for n in notes]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, stop_words="english")
    X = vectorizer.fit_transform(texts)
    S = cosine_similarity(X)

    G = nx.Graph()
    word_counts = [len(t.split()) for t in texts]
    wc_min, wc_max = min(word_counts), max(word_counts)

    for i, n in enumerate(notes):
        full_context = n.title + " " + n.text
        theme = assign_theme(full_context)
        sentiment = get_sentiment(full_context)
        
        file_timestamp = n.path.stat().st_mtime 
        date_str, js_timestamp = parse_robust_date(n.title, n.text, file_timestamp)
        sentiment_score = 1.0 if sentiment == "Positive" else (-1.0 if sentiment == "Negative" else 0.0)

        insight = get_insightful_quote(n.text)
        tags = extract_top_tags(n.text)

        G.add_node(
            n.note_id,
            title=n.title,
            text_preview=insight,
            full_text=n.text, 
            theme=theme,
            sentiment=sentiment,
            sentiment_score=sentiment_score,
            word_count=word_counts[i],
            date=date_str,
            timestamp=js_timestamp,
            tags=tags
        )

    for i, a in enumerate(notes):
        sims = []
        a_sentiment = get_sentiment(a.title + " " + a.text)
        
        for j in range(len(notes)):
            if i != j:
                b = notes[j]
                b_sentiment = get_sentiment(b.title + " " + b.text)
                text_sim = float(S[i, j])
                emotion_bonus = 0.20 if a_sentiment == b_sentiment else 0.0
                total_sim = text_sim + emotion_bonus
                sims.append((j, total_sim))
                
        sims.sort(key=lambda t: t[1], reverse=True)

        for j, sim in sims[:max_edges_per_node]:
            if mode == "islands" and sim < min_similarity:
                continue 
                
            b = notes[j]
            weight = sim if sim > 0.05 else 0.05 
            if not G.has_edge(a.note_id, b.note_id):
                G.add_edge(a.note_id, b.note_id, weight=weight)

    degree_cent = nx.degree_centrality(G)
    betweenness_cent = nx.betweenness_centrality(G) 

    for node_id in G.nodes:
        base_size = _scale(G.nodes[node_id]['word_count'], wc_min, wc_max, 10, 25)
        influence_bonus = degree_cent.get(node_id, 0) * 60
        G.nodes[node_id]['size'] = base_size + influence_bonus
        bridge_score = betweenness_cent.get(node_id, 0)
        G.nodes[node_id]['is_bridge'] = True if bridge_score > 0.05 else False

    return G, pd.DataFrame(), pd.DataFrame()

def export_pyvis(G: nx.Graph, out_html: Path) -> None:
    net = Network(height="100vh", width="100%", bgcolor="#070a12", font_color="#ffffff", directed=False)

    net.set_options("""
    {
      "physics": {
        "forceAtlas2Based": { "gravitationalConstant": -120, "centralGravity": 0.01, "springLength": 180, "springStrength": 0.04 },
        "solver": "forceAtlas2Based",
        "stabilization": { "iterations": 150 }
      },
      "edges": { "smooth": { "type": "continuous" }, "opacity": 0.4 },
      "interaction": { "hover": true, "zoomView": true, "navigationButtons": false, "hoverConnectedEdges": true }
    }
    """)

    PALETTE = {
        "Positive": "#00ffcc", 
        "Neutral": "#70a1ff",  
        "Negative": "#ff4757", 
        "Observation": "#bdc3c7"
    }

    js_node_database = {}

    for node, data in G.nodes(data=True):
        color = PALETTE.get(data.get('sentiment', 'Neutral'), "#ffffff")
        shape = 'star' if data.get('is_bridge') else 'dot'
        border_color = '#f1c40f' if data.get('is_bridge') else color

        display_label = f"{data['sentiment']}\n({data['theme']})"
        clean_preview = data['text_preview'].strip().replace('\n', ' ')
        bridge_text = "\n* CROSS-DISCIPLINARY BRIDGE *" if data.get('is_bridge') else ""
        tag_string = " ".join([f"#{t}" for t in data.get('tags', [])])
        
        plain_title = (
            f"File: {data['title']}\n"
            f"Theme: {data['theme']} | Date: {data['date']}\n"
            f"Tags: {tag_string}"
            f"{bridge_text}\n"
            f"----------------------------------------\n"
            f"\"{clean_preview}\""
        )
        
        js_node_database[node] = {
            "title": data['title'],
            "date": data['date'],
            "theme": data['theme'],
            "sentiment": data['sentiment'],
            "full_text": data['full_text'],
            "color": color
        }

        net.add_node(
            node,
            label=display_label,
            title=plain_title,
            size=data['size'],
            color={'background': color, 'border': border_color},
            shape=shape,
            group=data['theme'],
            timestamp=data['timestamp'],
            original_color=color,
            sentiment_score=data['sentiment_score']
        )

    for u, v, d in G.edges(data=True):
        net.add_edge(u, v, value=d['weight'] * 5)

    raw_html = net.generate_html()
    json_db = json.dumps(js_node_database)

    custom_ui_and_js = f"""
    <div style="position:fixed; top:20px; left:20px; z-index:1000; background:rgba(15,18,25,0.85); padding:20px; border-radius:12px; border:1px solid #333; color:white; font-family:sans-serif; width:280px; backdrop-filter: blur(10px);">
        <h3 style="margin:0 0 15px 0; font-size:16px; color:#00ffcc;">Constellation Engine</h3>
        
        <input type="text" id="search-box" placeholder="Search ideas..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #444; background:#000; color:#fff; margin-bottom:15px; box-sizing:border-box;">
        
        <label style="font-size:12px; color:#aaa;">Time Travel (Auto-Play):</label><br>
        <div style="display: flex; gap: 10px; margin-top:5px; align-items: center;">
            <button id="btn-play" style="padding:5px 10px; border:none; border-radius:4px; background:#f39c12; color:white; cursor:pointer; font-weight:bold; font-size:12px;">Play</button>
            <input type="range" id="time-slider" min="0" max="100" value="0" style="flex-grow: 1;">
        </div>
        <div id="time-display" style="font-size:11px; margin-bottom:15px; color:#00ffcc; text-align:right;">All Time</div>
        
        <button id="btn-tour" style="width:100%; padding:10px; margin-bottom:10px; border:none; border-radius:6px; background:#9b59b6; color:white; cursor:pointer; font-weight:bold;">Cinematic Tour</button>
        <button id="btn-surprise" style="width:100%; padding:10px; margin-bottom:10px; border:none; border-radius:6px; background:#3498db; color:white; cursor:pointer; font-weight:bold;">Surprise Me</button>
        <button id="btn-gravity" style="width:100%; padding:10px; border:none; border-radius:6px; background:#1abc9c; color:white; cursor:pointer; font-weight:bold;">Skeleton Gravity</button>
    </div>

    <div style="position:fixed; bottom:20px; left:20px; z-index:1000; background:rgba(0,0,0,0.6); padding:10px 15px; border-radius:8px; color:#aaa; font-family:sans-serif; font-size:12px; pointer-events:none;">
        Click a star to open the Reading Room. Click background to reset.
    </div>

    <div id="reading-room" style="position:fixed; top:0; right:-450px; width:400px; height:100vh; background:rgba(15,18,25,0.95); border-left:1px solid #444; transition: right 0.4s cubic-bezier(0.25, 0.8, 0.25, 1); padding:30px; box-sizing:border-box; overflow-y:auto; z-index:2000; color:white; font-family:sans-serif; backdrop-filter: blur(15px); box-shadow: -5px 0 25px rgba(0,0,0,0.5);">
        <button id="close-drawer" style="float:right; background:none; border:none; color:#aaa; font-size:24px; cursor:pointer; margin-top:-10px;">&times;</button>
        <h2 id="rr-title" style="color:#00ffcc; margin-top:0; font-size:22px; line-height:1.2;">Title</h2>
        <div style="font-size:12px; color:#aaa; margin-bottom:5px;" id="rr-meta">Date</div>
        <div style="font-size:12px; color:#70a1ff; margin-bottom:20px; font-weight:bold;" id="rr-tags">Theme | Sentiment</div>
        <hr style="border:0; border-top:1px solid #333; margin-bottom:20px;">
        <div id="rr-content" style="font-size:14px; line-height:1.6; white-space: pre-wrap; color:#ddd;">Content goes here...</div>
    </div>

    <script>
    var noteDatabase = {json_db};

    var audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    function playTone(freq, type, duration) {{
        if(audioCtx.state === 'suspended') audioCtx.resume();
        var osc = audioCtx.createOscillator();
        var gain = audioCtx.createGain();
        osc.type = type;
        osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
        gain.gain.setValueAtTime(0.05, audioCtx.currentTime); 
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + duration);
    }}

    setTimeout(function() {{
        var allNodes = nodes.get();
        var allEdges = edges.get();
        var isSkeleton = false;
        var isTouring = false;
        var tourTimeoutId = null; 
        var rrDrawer = document.getElementById('reading-room');

        network.on("beforeDrawing", function (ctx) {{
            var nodePositions = network.getPositions();
            var groups = {{}};
            allNodes.forEach(function(n) {{
                if(!n.hidden) {{
                    if(!groups[n.group]) groups[n.group] = [];
                    if(nodePositions[n.id]) groups[n.group].push(nodePositions[n.id]);
                }}
            }});
            
            for(var g in groups) {{
                var pts = groups[g];
                if(pts.length < 3) continue; 
                
                var minX = 99999, minY = 99999, maxX = -99999, maxY = -99999;
                pts.forEach(function(p) {{
                    if(p.x < minX) minX = p.x;
                    if(p.y < minY) minY = p.y;
                    if(p.x > maxX) maxX = p.x;
                    if(p.y > maxY) maxY = p.y;
                }});
                
                var pad = 60;
                ctx.fillStyle = "rgba(100, 150, 255, 0.03)"; 
                ctx.strokeStyle = "rgba(100, 150, 255, 0.1)"; 
                ctx.lineWidth = 2;
                
                ctx.beginPath();
                ctx.roundRect(minX - pad, minY - pad, (maxX - minX) + pad*2, (maxY - minY) + pad*2, 20);
                ctx.fill();
                ctx.stroke();
                
                ctx.font = "20px Arial";
                ctx.fillStyle = "rgba(255, 255, 255, 0.2)";
                ctx.fillText(g, minX - pad, minY - pad - 10);
            }}
        }});

        network.on("hoverNode", function (params) {{
            var node = nodes.get(params.node);
            if(node) {{
                if(node.sentiment_score > 0) playTone(880, 'sine', 1.5); 
                else if(node.sentiment_score < 0) playTone(220, 'triangle', 2.0); 
                else playTone(440, 'sine', 1.0); 
            }}
        }});

        network.on("click", function(params) {{
            if (params.nodes.length > 0) {{
                var selectedNodeId = params.nodes[0];
                var dbData = noteDatabase[selectedNodeId];
                
                document.getElementById('rr-title').innerText = dbData.title;
                document.getElementById('rr-title').style.color = dbData.color;
                document.getElementById('rr-meta').innerText = "Timeline: " + dbData.date;
                document.getElementById('rr-tags').innerText = dbData.theme + " | " + dbData.sentiment;
                document.getElementById('rr-content').innerText = dbData.full_text;
                
                rrDrawer.style.right = "0";
                
                var connectedNodes = network.getConnectedNodes(selectedNodeId);
                connectedNodes.push(selectedNodeId); 
                var updates = allNodes.map(function(n) {{
                    return {{ id: n.id, hidden: !connectedNodes.includes(n.id) }};
                }});
                nodes.update(updates);
                
                playTone(600, 'sine', 0.5); 
            }} else {{
                rrDrawer.style.right = "-450px";
                nodes.update(allNodes.map(n => ({{id: n.id, hidden: false}})));
                document.getElementById('time-slider').value = 100;
                document.getElementById('time-display').innerText = "All Time";
            }}
        }});

        document.getElementById('close-drawer').addEventListener('click', function() {{
            rrDrawer.style.right = "-450px";
        }});

        document.getElementById('search-box').addEventListener('input', function(e) {{
            var term = e.target.value.toLowerCase();
            var updates = [];
            allNodes.forEach(function(node) {{
                var isMatch = term === "" || node.label.toLowerCase().includes(term);
                if(!isMatch && node.title && node.title.toLowerCase().includes(term)) isMatch = true;
                if(!isMatch && noteDatabase[node.id].full_text.toLowerCase().includes(term)) isMatch = true;
                updates.push({{id: node.id, hidden: !isMatch}});
            }});
            nodes.update(updates);
        }});

        document.getElementById('btn-surprise').addEventListener('click', function() {{
            var visibleNodes = allNodes.filter(n => !n.hidden);
            if(visibleNodes.length === 0) return;
            var randomNode = visibleNodes[Math.floor(Math.random() * visibleNodes.length)];
            network.focus(randomNode.id, {{ scale: 1.5, animation: {{ duration: 1000, easingFunction: "easeInOutQuad" }} }});
            network.selectNodes([randomNode.id]);
        }});

        document.getElementById('btn-tour').addEventListener('click', function() {{
            if(isTouring) {{
                // Trigger Stop Tour
                isTouring = false;
                if(tourTimeoutId) clearTimeout(tourTimeoutId);
                this.innerText = "Cinematic Tour";
                this.style.background = "#9b59b6";
                // Unselect nodes and zoom out smoothly
                network.unselectAll();
                network.fit({{ animation: {{ duration: 1000, easingFunction: "easeInOutQuad" }} }});
                return;
            }}
            
            // Trigger Start Tour
            isTouring = true;
            this.innerText = "Stop Tour";
            this.style.background = "#c0392b";
            
            // Re-fetch all visible nodes and sort them
            var visibleNodes = allNodes.filter(n => !n.hidden);
            var sortedNodes = visibleNodes.slice().sort((a, b) => a.timestamp - b.timestamp);
            var i = 0;
            
            function nextStep() {{
                if(!isTouring) return; // Failsafe if stopped
                
                if(i >= sortedNodes.length) {{
                    isTouring = false;
                    document.getElementById('btn-tour').innerText = "Cinematic Tour";
                    document.getElementById('btn-tour').style.background = "#9b59b6";
                    network.unselectAll();
                    network.fit({{ animation: {{ duration: 1000, easingFunction: "easeInOutQuad" }} }});
                    return;
                }}
                
                var node = sortedNodes[i];
                network.focus(node.id, {{ scale: 1.2, animation: {{ duration: 2000, easingFunction: "easeInOutQuad" }} }});
                network.selectNodes([node.id]); 
                playTone(550 + (i*10), 'sine', 0.5); 
                
                i++;
                tourTimeoutId = setTimeout(nextStep, 3500); 
            }}
            nextStep();
        }});

        var playInterval = null;
        var slider = document.getElementById('time-slider');
        document.getElementById('btn-play').addEventListener('click', function() {{
            var btn = this;
            if (playInterval) {{
                clearInterval(playInterval);
                playInterval = null;
                btn.innerText = "Play";
                btn.style.background = "#f39c12";
            }} else {{
                btn.innerText = "Pause";
                btn.style.background = "#e74c3c";
                if (parseInt(slider.value) >= 100) slider.value = 0;
                playInterval = setInterval(function() {{
                    var currentVal = parseInt(slider.value);
                    if (currentVal >= 100) {{
                        clearInterval(playInterval);
                        playInterval = null;
                        btn.innerText = "Play";
                        btn.style.background = "#f39c12";
                    }} else {{
                        slider.value = currentVal + 2; 
                        slider.dispatchEvent(new Event('input')); 
                    }}
                }}, 150); 
            }}
        }});

        if(allNodes.length > 0) {{
            var times = allNodes.map(n => n.timestamp || 0).filter(t => t > 0);
            var minTime = Math.min(...times);
            var maxTime = Math.max(...times);
            slider.addEventListener('input', function(e) {{
                var percent = e.target.value / 100;
                if(percent === 0) {{
                    document.getElementById('time-display').innerText = "Empty...";
                    nodes.update(allNodes.map(n => ({{id: n.id, hidden: true}}))); 
                    return;
                }}
                if(percent === 1) {{
                    document.getElementById('time-display').innerText = "All Time";
                    nodes.update(allNodes.map(n => ({{id: n.id, hidden: false}})));
                    return;
                }}
                var cutoffTime = minTime + (maxTime - minTime) * percent;
                var cutoffDate = new Date(cutoffTime).toISOString().split('T')[0];
                document.getElementById('time-display').innerText = "Up to: " + cutoffDate;
                nodes.update(allNodes.map(n => ({{ id: n.id, hidden: (n.timestamp > cutoffTime) }})));
            }});
        }}

        document.getElementById('btn-gravity').addEventListener('click', function() {{
            isSkeleton = !isSkeleton;
            this.innerText = isSkeleton ? "Full Network" : "Skeleton Gravity";
            edges.update(allEdges.map(function(edge) {{
                return {{id: edge.id, hidden: isSkeleton ? (edge.value < 2.0) : false}};
            }}));
            network.setOptions({{ physics: {{ forceAtlas2Based: {{ gravitationalConstant: isSkeleton ? -50 : -120 }} }} }});
        }});

    }}, 1000); 
    </script>
    """

    final_html = raw_html.replace("</body>", custom_ui_and_js + "</body>")
    out_html.parent.mkdir(parents=True, exist_ok=True)
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(final_html)