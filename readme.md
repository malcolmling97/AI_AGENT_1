# 1️⃣ Clone repo
git clone https://github.com/yourorg/resume-agent-mvp.git
cd resume-agent-mvp

# 2️⃣ Create virtual environment
python3 -m venv venv

# 3️⃣ Activate it
# Mac/Linux
```
source venv/bin/activate
```
# Windows (PowerShell)
```
venv\Scripts\Activate.ps1
```

# 4️⃣ Install dependencies
```
pip install -r requirements.txt
```

# 5️⃣ Run the FastAPI app
```
uvicorn app:app --reload
```

# App runs on: http://127.0.0.1:8000
