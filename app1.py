import os
import re
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from typing import TypedDict, List
from dotenv import load_dotenv
from groq import Groq

# ==================================================
# 🔑 CONFIG & SETUP
# ==================================================
st.set_page_config(page_title="AI Syllabus Tutor", page_icon="🎓", layout="wide")

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY not found in .env file. Please set it to proceed.")
    st.stop()

MODEL_NAME = "llama-3.1-8b-instant"
client = Groq(api_key=GROQ_API_KEY)

# ==================================================
# 🧠 STATE MANAGEMENT
# ==================================================
class TutorState(TypedDict, total=False):
    syllabus: str
    topics: str
    topic_df: pd.DataFrame
    selected_topic: str
    explanation: str
    youtube_links: str
    quiz: str
    answer_key: str
    user_answer: str
    evaluation: str
    deep_dive: str

if "tutor_state" not in st.session_state:
    st.session_state.tutor_state = TutorState(
        syllabus="", topics="", topic_df=pd.DataFrame(), selected_topic="",
        explanation="", youtube_links="", quiz="", answer_key="", user_answer="", evaluation="", deep_dive=""
    )

if "app_step" not in st.session_state:
    st.session_state.app_step = "active"

# --------------------------------------------------
# EXIT SCREEN HANDLER
# --------------------------------------------------
if st.session_state.app_step == "exit":
    st.title("👋 Goodbye!")
    st.info("Thank you for using the AI Syllabus Tutor. You can close this tab now, or refresh the page to start over.")
    st.stop()

# ==================================================
# 🧹 HELPERS
# ==================================================
def parse_numbered_list(text: str) -> List[str]:
    items = []
    for line in text.split("\n"):
        line = line.strip()
        if not line: continue
        line = re.sub(r"^\d+[\.\)]\s*", "", line)
        line = re.sub(r"^[-*]\s*", "", line)
        line = line.replace("**", "")
        if len(line) > 2: items.append(line)
    return items

def reset_topic_state():
    st.session_state.tutor_state['explanation'] = ""
    st.session_state.tutor_state['youtube_links'] = ""
    st.session_state.tutor_state['quiz'] = ""
    st.session_state.tutor_state['answer_key'] = ""
    st.session_state.tutor_state['user_answer'] = ""
    st.session_state.tutor_state['evaluation'] = ""
    st.session_state.tutor_state['deep_dive'] = ""

# ==================================================
# 🤖 AGENTS
# ==================================================
def call_llm(prompt: str, temperature: float = 0.4) -> str:
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME, temperature=temperature,
            messages=[
                {"role": "system", "content": "You are an expert AI tutor."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ API Error: {str(e)}"

def planner_agent(syllabus: str):
    prompt = f"Break syllabus into numbered topics.\nRules:\n- Only numbered topics\n- No headings\n- Max 10 topics\nSyllabus:\n{syllabus}"
    topics = call_llm(prompt)
    return topics, parse_numbered_list(topics)

def teaching_agent(topic: str):
    prompt = f"Teach this topic clearly for beginner.\nTopic:\n{topic}\nInclude:\n1. Explanation\n2. Example\n3. Summary"
    return call_llm(prompt)

def youtube_agent(topic: str):
    prompt = f"Suggest 3 specific search queries to find the best educational YouTube videos on the topic: '{topic}'.\nFormat as markdown links pointing to https://www.youtube.com/results?search_query=..."
    return call_llm(prompt)

def quiz_agent(topic: str):
    quiz_prompt = f"Create 3 MCQs.\nTopic:\n{topic}\nRules:\n- Do NOT reveal answers\nFormat:\nQ1:\nQuestion\nA)\nB)\nC)\nD)\n..."
    key_prompt = f"Create answer key only.\nTopic:\n{topic}\nFormat:\nQ1: A\nQ2: C\nQ3: B"
    return call_llm(quiz_prompt), call_llm(key_prompt)

def evaluation_agent(answer_key: str, user_answer: str):
    prompt = f"Evaluate answers.\nCorrect Key:\n{answer_key}\nStudent Answers:\n{user_answer}\nReturn:\nScore: [X]/3\n2. Correct Answers\n3. Mistakes\n4. Suggestions"
    return call_llm(prompt)

def deep_dive_agent(topic: str):
    prompt = f"Deep dive into topic:\n{topic}\nInclude:\n1. Detailed explanation\n2. Advanced concepts\n3. Real-world examples\n4. Common mistakes"
    return call_llm(prompt)


# ==================================================
# 🚀 MAIN UI & NAVIGATION
# ==================================================
st.sidebar.title("🎓 AI Tutor Menu")
app_mode = st.sidebar.radio("Navigate", ["📅 Study Planner", "📖 Learning Mode", "📊 Analytics"])

state = st.session_state.tutor_state

# --------------------------------------------------
# PAGE 1: STUDY PLANNER
# --------------------------------------------------
if app_mode == "📅 Study Planner":
    st.title("📅 Setup Your Study Plan")
    st.markdown("---")
    
    syllabus_input = st.text_area("Paste your syllabus here:", value=state['syllabus'], height=150)

    if st.button("Generate Study Plan"):
        if syllabus_input.strip():
            with st.spinner("Analyzing syllabus and creating dashboard..."):
                state['syllabus'] = syllabus_input
                topics_text, topic_list = planner_agent(syllabus_input)
                
                df = pd.DataFrame({
                    "Topic": topic_list,
                    "Deadline": [date.today() + timedelta(days=(i+1)*2) for i in range(len(topic_list))],
                    "Status": ["Pending"] * len(topic_list),
                    "Quiz Score": [0] * len(topic_list)
                })
                state['topic_df'] = df
                st.success("Plan generated! Head to 'Learning Mode' on the sidebar.")
        else:
            st.warning("Please enter a syllabus first.")

    if not state['topic_df'].empty:
        st.subheader("Your Dashboard")
        edited_df = st.data_editor(
            state['topic_df'],
            column_config={
                "Topic": st.column_config.TextColumn("Topic", disabled=True),
                "Deadline": st.column_config.DateColumn("Deadline", format="MMM DD, YYYY"),
                "Status": st.column_config.SelectboxColumn("Status", options=["Pending", "In Progress", "Done"]),
                "Quiz Score": st.column_config.NumberColumn("Quiz Score", disabled=True)
            },
            hide_index=True, use_container_width=True
        )
        state['topic_df'] = edited_df

# --------------------------------------------------
# PAGE 2: LEARNING MODE
# --------------------------------------------------
elif app_mode == "📖 Learning Mode":
    st.title("📖 Interactive Study Mode")
    st.markdown("---")
    
    if state['topic_df'].empty:
        st.warning("Please set up your syllabus in the Study Planner first!")
        st.stop()

    # --- TOPIC SELECTION ---
    topic_list_from_df = state['topic_df']['Topic'].tolist()
    selected_topic = st.selectbox(
        "Choose a topic to learn today:", 
        options=topic_list_from_df,
        index=topic_list_from_df.index(state['selected_topic']) if state['selected_topic'] in topic_list_from_df else 0
    )
    
    if st.button("Generate Lesson"):
        state['selected_topic'] = selected_topic
        reset_topic_state()
        
        # Update Status to In Progress
        topic_idx = state['topic_df'][state['topic_df']['Topic'] == selected_topic].index[0]
        if state['topic_df'].at[topic_idx, 'Status'] == 'Pending':
            state['topic_df'].at[topic_idx, 'Status'] = 'In Progress'
        
        with st.spinner("Preparing lesson, videos & quiz..."):
            state['explanation'] = teaching_agent(selected_topic)
            state['youtube_links'] = youtube_agent(selected_topic)
            quiz_text, answer_key = quiz_agent(selected_topic)
            state['quiz'] = quiz_text
            state['answer_key'] = answer_key

    # --- DISPLAY LESSON & QUIZ ---
    if state['explanation']:
        st.markdown("---")
        st.header(f"🧠 {state['selected_topic']}")
        
        with st.expander("📖 Read Explanation", expanded=True):
            st.write(state['explanation'])

        if state['youtube_links']:
            with st.expander("📺 Recommended YouTube Searches", expanded=False):
                st.markdown(state['youtube_links'])

        st.subheader("📝 Quiz Time!")
        st.info(state['quiz'])
        user_answers = st.text_input("Enter your answers (e.g., Q1:A, Q2:B, Q3:C):", value=state['user_answer'])
        
        if st.button("Submit Answers"):
            if user_answers.strip():
                with st.spinner("Grading..."):
                    state['user_answer'] = user_answers
                    eval_text = evaluation_agent(state['answer_key'], user_answers)
                    state['evaluation'] = eval_text
                    
                    # Update status to Done
                    topic_idx = state['topic_df'][state['topic_df']['Topic'] == state['selected_topic']].index[0]
                    state['topic_df'].at[topic_idx, 'Status'] = 'Done'
                    
                    # Extract score using regex
                    score_match = re.search(r'Score:\s*(\d)', eval_text)
                    if score_match:
                        state['topic_df'].at[topic_idx, 'Quiz Score'] = int(score_match.group(1))

        # --- EVALUATION & OPTIONS MENU ---
        if state['evaluation']:
            st.markdown("---")
            st.header("📊 Evaluation Results")
            st.success(state['evaluation'])
            
            if state['deep_dive']:
                st.markdown("### 🚀 Deep Dive")
                st.write(state['deep_dive'])

            st.markdown("---")
            st.subheader("🔽 Options:")
            
            next_action = st.radio(
                "What would you like to do next?",
                options=[
                    "1. Deep dive into this topic",
                    "2. Choose another topic from current syllabus",
                    "3. Start a completely new syllabus",
                    "4. Exit App"
                ],
                label_visibility="collapsed"
            )
            
            if st.button("👉 Proceed"):
                if next_action.startswith("1"):
                    with st.spinner("Generating advanced content..."):
                        state['deep_dive'] = deep_dive_agent(state['selected_topic'])
                        st.rerun()
                
                elif next_action.startswith("2"):
                    reset_topic_state() 
                    st.rerun()
                    
                elif next_action.startswith("3"):
                    st.session_state.tutor_state = TutorState(
                        syllabus="", topics="", topic_df=pd.DataFrame(), selected_topic="",
                        explanation="", youtube_links="", quiz="", answer_key="", user_answer="", evaluation="", deep_dive=""
                    )
                    st.rerun()
                    
                elif next_action.startswith("4"):
                    st.session_state.app_step = "exit"
                    st.rerun()

# --------------------------------------------------
# PAGE 3: ANALYTICS DASHBOARD
# --------------------------------------------------
elif app_mode == "📊 Analytics":
    st.title("📊 Learning Analytics Dashboard")
    st.markdown("---")
    
    if state['topic_df'].empty:
        st.warning("No data yet. Go to the Study Planner to generate a syllabus!")
        st.stop()

    df = state['topic_df']
    
    col1, col2, col3 = st.columns(3)
    total_topics = len(df)
    done_topics = len(df[df['Status'] == 'Done'])
    avg_score = df[df['Status'] == 'Done']['Quiz Score'].mean() if done_topics > 0 else 0
    
    col1.metric("Topics Completed", f"{done_topics} / {total_topics}")
    col2.metric("Overall Progress", f"{int((done_topics/total_topics)*100)}%")
    col3.metric("Avg. Quiz Score", f"{avg_score:.1f} / 3")

    st.markdown("---")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        st.subheader("Completion Status")
        status_counts = df['Status'].value_counts().reset_index()
        status_counts.columns = ['Status', 'Count']
        fig_pie = px.pie(status_counts, values='Count', names='Status', hole=0.4, 
                         color='Status', color_discrete_map={"Done":"#00CC96", "In Progress":"#FFA15A", "Pending":"#636EFA"})
        st.plotly_chart(fig_pie, use_container_width=True)

    with chart_col2:
        st.subheader("Quiz Performance")
        attempted_df = df[df['Status'] == 'Done']
        if not attempted_df.empty:
            fig_bar = px.bar(attempted_df, x='Topic', y='Quiz Score', 
                             text_auto=True, color='Quiz Score', range_y=[0, 3],
                             color_continuous_scale="Blues")
            fig_bar.update_layout(xaxis=dict(showticklabels=False)) 
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Complete a quiz to see your performance chart!")

    st.markdown("---")
    st.subheader("Detailed Timeline")
    st.dataframe(df, use_container_width=True)
