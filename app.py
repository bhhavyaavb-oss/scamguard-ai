import streamlit as st
import requests
import re

# 1. OpenRouter API Key
API_KEY = st.secrets.get("OPENROUTER_API_KEY","")

# 2. Built-in Smart Cybersecurity Scanner (Backup + Instant Analysis)
def smart_local_scan(text):
    score = 0
    reasons = []
    text_lower = text.lower()
    
    # Check URLs
    urls = re.findall(r'https?://[^\s]+', text)
    for u in urls:
        if u.startswith("http://"):
            score += 30
            reasons.append("Insecure HTTP link detected (no SSL encryption).")
        if any(ext in u.lower() for ext in [".xyz", ".top", ".tk", ".ml", ".ga", ".cf", "bit.ly", "tinyurl"]):
            score += 35
            reasons.append("Suspicious or shortened domain extension detected.")
            
    # Check Scam Keywords
    scam_words = ["lottery", "won", "winner", "prize", "otp", "kyc", "bank account", "blocked",
        "urgent", "claim", "free money", "lakh", "crore", "click here", "fedex",
        "courier", "parcel", "customs", "illegal", "police", "arrest", "warrant",
        "skype", "cbi", "trai", "aadhaar", "pan card", "suspended", "verify now",
        "part time job", "work from home", "telegram task", "refund"]
    found_words = [w for w in scam_words if w in text_lower]
    if found_words:
        score += min(len(found_words) * 25, 85)
        reasons.append(f"High-risk scam keywords found: {', '.join(found_words[:4])}")
        
    score = min(score, 98)
    if score >= 60:
        verdict = "🚨 HIGH RISK SCAM"
        tip = "Do NOT click any links or share your OTP/bank details. Block and delete immediately."
    elif score >= 25:
        verdict = "⚠️ SUSPICIOUS"
        tip = "Verify the sender through official channels before taking any action."
    else:
        verdict = "✅ SAFE"
        tip = "No obvious scam patterns found, but always stay cautious with unknown senders."
        if not reasons:
            reasons.append("No suspicious links or high-risk phishing keywords detected.")
            
    reason_text = "\n".join([f"* {r}" for r in reasons])
    return f"### Verdict: {verdict}\n**Risk Score:** {score}%\n\n**Why?**\n{reason_text}\n\n**Safety Tip:** {tip}"

# 3. Page Design
st.set_page_config(page_title="ScamGuard AI", page_icon="🛡️", layout="centered")
st.title("🛡️ ScamGuard AI")
st.subheader("Smart Phishing, Scam & Fake News Detector")
st.write("WhatsApp forwards, suspicious links, SMS, or fake messages can paste here. AI will check it!")

user_input = st.text_area("Message or Link can paste here:", height=150)

if st.button("Analyze with AI 🔍", type="primary"):
    if not user_input.strip():
        st.warning("⚠️ Dayavayi oru link allenkil message paste cheyyoo!")
    else:
        with st.spinner("🤖 Analyzing message & links..."):
            ai_success = False
            if API_KEY and API_KEY.startswith("sk-or-"):
                try:
                    prompt = f"Analyze this message/link for phishing or scam. Give Verdict (✅ SAFE / ⚠️ SUSPICIOUS / 🚨 HIGH RISK SCAM), Risk Score (0-100%), 2-3 bullet points Why, and 1 Safety Tip:\n\n{user_input}"
                    res = requests.post(
                        "https://openrouter.ai",
                        headers={
                            "Authorization": f"Bearer {API_KEY}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": "openrouter/free",
                            "messages": [{"role": "user", "content": prompt}]
                        },
                        timeout=12
                    )
                    if res.status_code == 200 and res.text.strip():
                        data = res.json()
                        if "choices" in data:
                            st.markdown("---")
                            st.markdown(data["choices"][0]["message"]["content"])
                            ai_success = True
                except Exception:
                    pass
            
            if not ai_success:
                st.markdown("---")
                st.markdown(smart_local_scan(user_input))
