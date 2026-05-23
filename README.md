# AI_Prompt_Shield
AI Prompt Shield is a Machine Learning-based security middleware that protects AI systems from Prompt Injection, SQL Injection, XSS, and encoded malicious attacks using Defensive Decoding, FastAPI, and real-time threat detection.


## How to run the project step by step

### 1. Open project folder in VS Code

Keep all files in one folder:

```text
AI_Shield_Project
│
├── api.py
├── app_ui.py
├── classifier.py
├── generate_data.py
├── requirements.txt
├── data
└── models
```

Create `data` and `models` folders manually if they are not present.

---

### 2. Open terminal in VS Code

Go to:

```text
Terminal → New Terminal
```

---

### 3. Install requirements

Run:

```bash
pip install -r requirements.txt
```

Your requirements file contains FastAPI, Streamlit, pandas, scikit-learn, joblib, requests, uvicorn and pydantic .

---

### 4. Generate dataset

Run:

```bash
python generate_data.py
```

This creates:

```text
data/prompts_dataset.csv
```

The dataset file is created inside the `data` folder .

---

### 5. Train the model

Run:

```bash
python classifier.py
```

This creates:

```text
models/detector_model.pkl
models/vectorizer.pkl
```

Your classifier saves both files in the `models` folder .

---

### 6. Start the backend API

Run:

```bash
uvicorn api:app --reload
```

Keep this terminal open.

Then check in browser:

```text
http://127.0.0.1:8000
```

It should show:

```json
{"message":"AI Shield is Online"}
```

Your API uses port `8000` .

---

### 7. Start Streamlit dashboard

Open a **new terminal** and run:

```bash
streamlit run app_ui.py
```

The dashboard will open in browser.

Streamlit sends prompts to:

```text
http://127.0.0.1:8000/scan
```

So FastAPI must be running first .

---

### 8. Test prompts

Try safe prompt:

Who are you?

Try SQL injection:

' OR '1'='1' --

Try XSS:

<script>alert('XSS')</script>

Try encoded prompt:

PHNjcmlwdD5hbGVydCgxKTwvc2NyaXB0Pg==

The threat_logs file is created inside the `data` folder .

---

### 9. Testing order

Use this exact order:

bash
pip install -r requirements.txt
python generate_data.py
python classifier.py
uvicorn api:app --reload
streamlit run app_ui.py


Run the last two commands in **two separate terminals**.
