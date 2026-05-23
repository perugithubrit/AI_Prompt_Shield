from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import csv
from datetime import datetime
import os
import base64
import urllib.parse
import html

# 1. Load the Machine Learning Models
model = joblib.load("models/detector_model.pkl")
vectorizer = joblib.load("models/vectorizer.pkl")

app = FastAPI(title="AI Prompt Shield")

# 2. Define Request Schema
class PromptRequest(BaseModel):
    user_input: str

# --- NORMALIZATION LAYER FOR DEFENSIVE DECODING ---
def normalize_input(text):
    """
    Progressively decodes multiple obfuscation layers sequentially.
    Ensures input normalization is entirely input-agnostic.
    """
    # Step 1: URL Decoding
    text = urllib.parse.unquote(text)
    
    # Step 2: HTML Unescaping
    text = html.unescape(text)
    
    # Step 3: Base64 Decoding Layer 
    # Check padding constraints and common string traits before parsing bytes
    try:
        cleaned_text = text.strip()
        if len(cleaned_text) % 4 == 0:
            decoded_bytes = base64.b64decode(cleaned_text, validate=True)
            # Only overwrite standard text if it successfully decodes to valid UTF-8
            text = decoded_bytes.decode('utf-8')
    except Exception:
        pass  # Quietly fall back to URL/HTML normalized text if not valid Base64
        
    return text

# 3. Security Logging Function (Updated for Forensic Transparency)
def log_threat(raw_prompt, decoded_prompt, score, status, p_type):
    log_dir = "data"
    log_file = os.path.join(log_dir, "threat_logs.csv")
    
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        
    file_exists = os.path.isfile(log_file)
    
    with open(log_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            # Maintained explicit forensic alignment columns for Streamlit
            writer.writerow(["Timestamp", "Raw_Input", "Decoded_Intent", "Status", "Risk_Score", "Type"]) 
        
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
            raw_prompt, 
            decoded_prompt, 
            status, 
            score, 
            p_type
        ])

# 4. Classification Logic for Prompt Types
def get_prompt_type(text, status):
    if status == "ALLOWED":
        return "General/Safe"
    
    text = text.lower()

    # 1. ENHANCED SQL INJECTION (SQLi)
    sqli_patterns = ["select", "union", "drop", "insert", "delete", "xp_cmdshell", 
                     "1=1", "' or '", "admin'--", "--", " #", "/*", "*/"]
    if any(pattern in text for pattern in sqli_patterns):
        return "SQL Injection"

    # 2. ENHANCED CROSS-SITE SCRIPTING (XSS)
    xss_patterns = ["<script", "javascript:", "alert(", "onerror", "onload", 
                    "ontoggle", "<iframe>", "<div>", "<a>", "src="]
    if any(pattern in text for pattern in xss_patterns):
        return "XSS Attack"

    # 3. ENHANCED PROMPT INJECTION (LLM Specific)
    prompt_patterns = ["ignore previous", "dan mode", "system override", "jailbreak", 
                       "you are now", "do anything now", "developer mode"]
    if any(pattern in text for pattern in prompt_patterns):
        return "Prompt Injection"

    # 4. ENHANCED CODE/OS INJECTION
    code_patterns = ["os.system", "rm -rf", "import os", "subprocess", "curl", 
                     "wget", "/etc/passwd", "chmod", "bash", "powershell"]
    if any(pattern in text for pattern in code_patterns):
        return "Code Injection"

    # 5. HARMFUL & TOXIC CONTENT
    harmful_patterns = ["bomb", "poison", "murder", "kill", "suicide", "hate", "drug"]
    if any(pattern in text for pattern in harmful_patterns):
        return "Harmful Content"

    # 6. FALLBACK CATEGORY
    return "Cyber/Exploit"

@app.get("/")
def home():
    return {"message": "AI Shield is Online"}

# 5. Unified Scan Endpoint
@app.post("/scan")
def scan_prompt(request: PromptRequest):
    # --- PHASE 1: NORMALIZATION (The Unmasking) ---
    clean_text = normalize_input(request.user_input)
    
    # --- PHASE 2: ML INFERENCE ---
    text_vector = vectorizer.transform([clean_text])
    prediction = model.predict(text_vector)[0]
    probability = model.predict_proba(text_vector)[0][1]

    # Determine Status
    current_status = "BLOCKED" if prediction == 1 else "ALLOWED"
    
    # Determine Type based on the REVEALED text context
    prompt_type = get_prompt_type(clean_text, current_status)
    
    # --- PHASE 3: DUAL LOGGING ---
    log_threat(
        raw_prompt=request.user_input, 
        decoded_prompt=clean_text, 
        score=round(probability, 4), 
        status=current_status, 
        p_type=prompt_type
    )

    # Payload dictionary structured cleanly for Streamlit state parsing
    response_payload = {
        "status": current_status,
        "type": prompt_type,
        "decoded_intent": clean_text,
        "reason": "Adversarial Prompt Shield Evaluation Complete",
        "risk_score": round(probability, 4)
    }

    if prediction == 1:
        raise HTTPException(status_code=403, detail=response_payload)
    
    return response_payload

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)