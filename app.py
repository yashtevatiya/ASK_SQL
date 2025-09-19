import streamlit as st
from sql_agent.agent import GeminiSQLAgent
from sql_agent.scoring import ScoringUtils
from sql_agent.semantic import SemanticUtils
from sql_agent.database import VideoDatabase
import os
import base64

# Set page config for Apple-style look
st.set_page_config(page_title="Hybrid Video Search", page_icon="🔎", layout="wide")



# Apple-inspired sleek, glassmorphic chatbot UI
st.markdown("""
<style>
body {
    font-family: 'SF Pro Display', 'Segoe UI', Arial, sans-serif;
    background: linear-gradient(120deg, #0071e3 0%, #34c759 100%);
}
.apple-header {
    font-size: 3.2em;
    font-weight: 800;
    color: #0071e3;
    margin-top: 2em;
    margin-bottom: 0.5em;
    text-align: center;
    letter-spacing: -2px;
    text-shadow: 0 2px 24px #34c759;
}
.apple-sub {
    font-size: 1.3em;
    color: #34c759;
    text-align: center;
    margin-bottom: 2em;
}
.glassbox {
    background: rgba(255,255,255,0.8);
    border-radius: 32px;
    padding: 2.5em 2em 2em 2em;
    margin: 2em auto;
    max-width: 700px;
    box-shadow: 0 8px 32px rgba(0,113,227,0.08);
    backdrop-filter: blur(12px);
}
.chatinput {
    background: #e3f6fa;
    border-radius: 16px;
    padding: 1.2em;
    margin-bottom: 1.2em;
    font-size: 1.15em;
    border: none;
    width: 100%;
    box-shadow: 0 2px 8px #34c759;
}
.chatbtn {
    background: linear-gradient(90deg, #0071e3 0%, #34c759 100%);
    color: #fff;
    font-weight: 900;
    border: none;
    border-radius: 14px;
    padding: 1em 2.5em;
    font-size: 1.2em;
    cursor: pointer;
    margin-top: 1em;
    box-shadow: 0 4px 16px #34c759;
    transition: all 0.2s;
    letter-spacing: 1px;
}
.chatbtn:hover {
    background: linear-gradient(90deg, #34c759 0%, #0071e3 100%);
    transform: scale(1.05);
    box-shadow: 0 8px 32px #0071e3;
}
.chatbubble {
    background: rgba(245,246,250,0.95);
    border-radius: 18px;
    padding: 1.1em 1.7em;
    margin: 1.2em 0;
    box-shadow: 0 2px 8px #34c759;
    font-size: 1.13em;
    color: #222;
}
.chatbubble.user {
    background: #e3e6ee;
    color: #0071e3;
    text-align: right;
}
.chatbubble.agent {
    background: #fff;
    color: #34c759;
    text-align: left;
}
.sidebar .feature {
    background: rgba(255,255,255,0.7);
    border-radius: 14px;
    padding: 1em 1.2em;
    margin-bottom: 1em;
    font-size: 1em;
    color: #222;
    box-shadow: 0 2px 8px #e3e6ee;
}
.sidebar-title {
    font-size: 1.3em;
    font-weight: 700;
    color: #0071e3;
    margin-bottom: 1em;
    text-align: left;
}
</style>
""", unsafe_allow_html=True)




# (Sidebar removed)






# Adaptive framing and header (no forced full-page height/width)
st.markdown('''
<div style="background:linear-gradient(120deg, #0071e3 0%, #34c759 100%);padding-top:2em;padding-bottom:2em;">
    <div style="background:rgba(255,255,255,0.85);border-radius:32px;box-shadow:0 8px 32px rgba(60,60,60,0.08);backdrop-filter:blur(12px);padding:2.5em 2em 2em 2em;text-align:center;margin:0 auto;width:90%;max-width:700px;">
        <div class="main-header" style="font-size:3.2em;font-weight:800;color:#0071e3;letter-spacing:-2px;text-shadow:0 2px 24px #34c759;">SQL Agent</div>
    </div>
</div>
''', unsafe_allow_html=True)







# Chatbot input area (glassmorphic, styled search bar)
st.markdown('''
<div class="glassbox" style="display:flex;flex-direction:column;align-items:center;">
  <input id="chat_input_box" name="chat_input_box" type="text" placeholder="Type your video search query..." style="width:90%;max-width:500px;padding:1.2em 1.5em;font-size:1.15em;border-radius:16px;border:none;box-shadow:0 2px 8px #34c759;margin-bottom:1.2em;background:#e3f6fa;outline:none;" />
  <button id="mic_btn" style="margin-top:0.5em;padding:0.7em 1.2em;border-radius:50%;background:#0071e3;color:#fff;border:none;box-shadow:0 2px 8px #34c759;cursor:pointer;font-size:1.3em;">
    <span style="font-size:1.3em;">🎤</span>
  </button>
</div>
<script>
const micBtn = document.getElementById('mic_btn');
const inputBox = document.getElementById('chat_input_box');
if (micBtn && window.hasOwnProperty('webkitSpeechRecognition')) {
  micBtn.onclick = () => {
    const recognition = new webkitSpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      inputBox.value = transcript;
      inputBox.dispatchEvent(new Event('input', { bubbles: true }));
    };
    recognition.start();
  };
}
</script>
''', unsafe_allow_html=True)
query = st.text_input("", value="", key="chat_input")

# Sidebar for previous chats
import streamlit as st
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []
with st.sidebar:
    st.markdown("<h3 style='margin-top:2em;'>Previous Chats</h3>", unsafe_allow_html=True)
    if st.session_state["chat_history"]:
        for i, chat in enumerate(st.session_state["chat_history"]):
            st.markdown(f'<div style="margin-bottom:1em;padding:1em;border-radius:12px;background:#f5f6fa;box-shadow:0 2px 8px #e3e6ee;">'
                        f'<b>Query {i+1}:</b> {chat["query"]}<br>'
                        f'<b>Enhanced:</b> {chat["enhanced_query"]}'
                        '</div>', unsafe_allow_html=True)
        
            # --- CSV Download Button for Latest Results ---
            import pandas as pd
            if st.session_state["chat_history"]:
                latest_results = st.session_state["chat_history"][-1].get("results", [])
                if latest_results:
                    df = pd.DataFrame(latest_results, columns=["Video ID", "Score"])
                    st.download_button(
                        label="Download Results as CSV",
                        data=df.to_csv(index=False),
                        file_name="search_results.csv",
                        mime="text/csv",
                        help="Download the latest search results as a CSV file."
                    )

# Read Gemini API key and prompt tuning from environment
api_key = os.getenv("GEMINI_API_KEY")
prompt_tuning = os.getenv("PROMPT_TUNING")

# If API key is missing, show only the search bar and stop further UI
if not api_key:
    st.stop()

# Initialize agent and database
agent = GeminiSQLAgent(gemini_api_key=api_key)
db = VideoDatabase()
scoring = ScoringUtils(db_path=agent.db_path)
semantic = SemanticUtils()

# Session state for chat history
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []




if st.button("Send", key="search_btn"):
    try:
        # Gather previous chat context for follow-up queries
        previous_context = "\n".join([f"User: {c['query']}\nAgent: {c['enhanced_query']}" for c in st.session_state["chat_history"]])
        context_query = f"{previous_context}\nUser: {query}" if previous_context else query
        enhanced_query = agent.enhance_query(context_query, prompt_tuning=prompt_tuning if prompt_tuning else None)
        schemas = db.get_all_table_schemas()
        field_values = db.get_all_field_values()
        sql_query = agent.generate_sql_query(context_query, enhanced_query, schemas, field_values, prompt_tuning=prompt_tuning if prompt_tuning else None)
        candidates = agent.execute_sql_query(sql_query)
        query_terms = enhanced_query.lower().split()
        bm25_scores = scoring.compute_multi_field_scores(enhanced_query, query_terms, candidates)
        bm25_scores_norm = scoring.soft_max_normalize(bm25_scores)
        candidate_texts = [c[1] for c in candidates]
        semantic_scores = semantic.compute_semantic_similarity(enhanced_query, candidate_texts)
        semantic_scores_norm = scoring.soft_max_normalize(semantic_scores)
        hybrid_scores = 0.4 * bm25_scores_norm + 0.6 * semantic_scores_norm
        score_mapping = {str(c[0]): float(hybrid_scores[i]) for i, c in enumerate(candidates)}
        sorted_items = sorted(score_mapping.items(), key=lambda x: x[1], reverse=True)
        # Save to chat history
        st.session_state["chat_history"].append({
            "query": query,
            "enhanced_query": enhanced_query,
            "results": [(video_id, score) for video_id, score in sorted_items[:10]]
        })
    except Exception:
        pass




# Sleek glassmorphic chatbot UI with spicy button
st.markdown("""
<style>
body {
    font-family: 'SF Pro Display', 'Segoe UI', Arial, sans-serif;
    background: linear-gradient(120deg, #0071e3 0%, #34c759 100%);
}
.main-header {
    font-size: 3.2em;
    font-weight: 800;
    color: #0071e3;
    margin-top: 2em;
    margin-bottom: 0.5em;
    text-align: center;
    letter-spacing: -2px;
    text-shadow: 0 2px 24px #34c759;
}
.main-sub {
    font-size: 1.3em;
    color: #34c759;
    text-align: center;
    margin-bottom: 2em;
}
.glassbox {
    background: rgba(255,255,255,0.8);
    border-radius: 32px;
    padding: 2.5em 2em 2em 2em;
    margin: 2em auto;
    max-width: 700px;
    box-shadow: 0 8px 32px rgba(0,113,227,0.08);
    backdrop-filter: blur(12px);
}
.chatinput {
    background: #e3f6fa;
    border-radius: 16px;
    padding: 1.2em;
    margin-bottom: 1.2em;
    font-size: 1.15em;
    border: none;
    width: 100%;
    box-shadow: 0 2px 8px #34c759;
}
.chatbtn {
    background: linear-gradient(90deg, #0071e3 0%, #34c759 100%);
    color: #fff;
    font-weight: 900;
    border: none;
    border-radius: 14px;
    padding: 1em 2.5em;
    font-size: 1.2em;
    cursor: pointer;
    margin-top: 1em;
    box-shadow: 0 4px 16px #34c759;
    transition: all 0.2s;
    letter-spacing: 1px;
}
.chatbtn:hover {
    background: linear-gradient(90deg, #34c759 0%, #0071e3 100%);
    transform: scale(1.05);
    box-shadow: 0 8px 32px #0071e3;
}
.chatbubble {
    background: rgba(245,246,250,0.95);
    border-radius: 18px;
    padding: 1.1em 1.7em;
    margin: 1.2em 0;
    box-shadow: 0 2px 8px #34c759;
    font-size: 1.13em;
    color: #222;
}
.chatbubble.user {
    background: #e3e6ee;
    color: #0071e3;
    text-align: right;
}
.chatbubble.agent {
    background: #fff;
    color: #34c759;
    text-align: left;
}
</style>
""", unsafe_allow_html=True)
