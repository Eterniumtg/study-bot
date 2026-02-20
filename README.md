# Study Bot — AI Study Assistant

An AI-powered chatbot that answers study-related questions and remembers conversation history using MongoDB.

## Tech Stack
- **FastAPI** — Web framework
- **LangChain + Groq** — LLM integration
- **MongoDB** — Chat history persistence
- **Render** — Deployment

---

## Step-by-Step Setup Instructions

### Step 1: Get Your API Keys

**Groq API Key (Free):**
1. Go to https://console.groq.com
2. Sign up / Log in
3. Click "API Keys" → "Create API Key"
4. Copy the key

**MongoDB URI:**
- **Option A (Cloud - Recommended):** Go to https://www.mongodb.com/cloud/atlas → Create free cluster → Connect → Copy connection string
- **Option B (Local):** Install MongoDB locally, URI = `mongodb://localhost:27017`

---

### Step 2: Clone / Setup the Project

```bash
# Clone your repo (or create folder)
git clone https://github.com/YOUR_USERNAME/study-bot.git
cd study-bot
```

---

### Step 3: Create Virtual Environment & Install Dependencies

```bash
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

---

### Step 4: Configure Environment Variables

```bash
cp .env.example .env
```

Open `.env` and fill in:
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/studybot
```

---

### Step 5: Run Locally

```bash
uvicorn main:app --reload
```

Visit: http://localhost:8000
Docs: http://localhost:8000/docs

---

### Step 6: Test the API

**Send a chat message:**
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "student1",
    "message": "Explain Newton'\''s laws of motion",
    "session_id": "physics-session"
  }'
```

**Get chat history:**
```bash
curl "http://localhost:8000/history/student1?session_id=physics-session"
```

Or use the interactive docs at: http://localhost:8000/docs

---

### Step 7: Push to GitHub

```bash
git init
git add .
git commit -m "Initial Study Bot implementation"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/study-bot.git
git push -u origin main
```

---

### Step 8: Deploy on Render

1. Go to https://render.com → Sign up / Log in
2. Click **"New"** → **"Web Service"**
3. Connect your GitHub repo
4. Fill in:
   - **Name:** study-bot-api
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add **Environment Variables:**
   - `GROQ_API_KEY` = your key
   - `MONGO_URI` = your MongoDB URI
6. Click **"Create Web Service"**
7. Wait ~2 minutes → your API is live!

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome message |
| POST | `/chat` | Send a message to Study Bot |
| GET | `/history/{user_id}` | Get chat history |
| DELETE | `/history/{user_id}` | Clear chat history |
| GET | `/health` | Health check |

---

## Sample Request Body for `/chat`

```json
{
  "user_id": "student1",
  "message": "What is photosynthesis?",
  "session_id": "biology-class"
}
```

## Sample Response

```json
{
  "user_id": "student1",
  "session_id": "biology-class",
  "user_message": "What is photosynthesis?",
  "bot_response": "Photosynthesis is the process by which plants use sunlight, water, and carbon dioxide to produce oxygen and energy in the form of glucose...",
  "timestamp": "2026-02-20T10:30:00.000Z"
}
```
