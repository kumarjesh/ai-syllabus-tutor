# 🎓 AI Syllabus Tutor

An intelligent, interactive learning assistant that transforms any syllabus into a structured study plan, teaches topics, generates quizzes, and tracks your progress — all in one place.

---

## 🚀 Features

### 📅 Study Planner

* Convert any syllabus into **structured topics**
* Automatically generate **deadlines**
* Track progress with status:

  * Pending
  * In Progress
  * Done

### 📖 Learning Mode

* AI-generated **topic explanations**
* Beginner-friendly teaching with:

  * Explanation
  * Examples
  * Summary
* Curated **YouTube search links**
* Auto-generated **MCQ quizzes**
* Instant **evaluation and feedback**

### 📊 Analytics Dashboard

* Track:

  * Completed topics
  * Progress %
  * Average quiz score
* Visual insights:

  * Pie chart (status)
  * Bar chart (quiz performance)
* Full study timeline

---

## 🧠 Tech Stack

* **Frontend/UI**: Streamlit
* **Backend AI**: Groq API (LLM - LLaMA 3.1)
* **Data Handling**: Pandas
* **Visualization**: Plotly
* **Environment Management**: uv / venv

---

## 📁 Project Structure

```
AITutorProj/
│── app.py
│── .env
│── .venv/
│── requirements.txt (optional)
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository

```bash
git clone <https://github.com/kumarjesh/ai-syllabus-tutor.git>
cd AITutorProj
```

---

### 2️⃣ Create Virtual Environment (using uv)

```bash
uv venv
```

Activate it:

**Windows (CMD):**

```bash
.venv\Scripts\activate.bat
```

**Windows (PowerShell):**

```bash
.venv\Scripts\Activate
```

---

### 3️⃣ Install Dependencies

```bash
uv pip install streamlit pandas plotly python-dotenv groq
```

---

### 4️⃣ Setup Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key_here
```

---

### 5️⃣ Run the Application

```bash
streamlit run app.py
```

Then open:

```
http://localhost:8501
```

---

## 🧪 How It Works

1. Paste your syllabus
2. Generate study plan
3. Pick a topic
4. Learn → Watch → Take quiz
5. Get evaluation
6. Track progress in analytics

---

## 🧩 Key Components

### 🤖 AI Agents

* **Planner Agent** → Breaks syllabus into topics
* **Teaching Agent** → Explains concepts
* **YouTube Agent** → Suggests learning videos
* **Quiz Agent** → Generates MCQs + answers
* **Evaluation Agent** → Grades answers
* **Deep Dive Agent** → Advanced explanations

---

## 📌 Example Workflow

```
Input: "Data Structures syllabus"

↓
Generated Topics:
1. Arrays
2. Linked Lists
3. Stacks
...

↓
Learn → Quiz → Evaluate → Track Progress
```

---

## ⚠️ Common Issues

### ❌ Streamlit warnings (ScriptRunContext)

**Fix:**

```bash
streamlit run app.py
```

### ❌ API Key Error

Make sure `.env` contains:

```
GROQ_API_KEY=your_key
```

---

## 🌟 Future Improvements

* User authentication
* Save progress to database
* Personalized learning paths
* Voice-based tutor
* Real YouTube video embedding

---

## 🤝 Contributing

Feel free to fork this repo and improve it!

---

## 📜 License

This project is open-source and free to use.

---

## 🙌 Acknowledgements

* Groq for fast LLM inference
* Streamlit for rapid UI development
* Plotly for visualization

---

## 💡 Author

**Rajesh Kumar P**

---

👉 If you like this project, consider giving it a ⭐
