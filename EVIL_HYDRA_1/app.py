from flask import Flask, request, jsonify, render_template, session
import random
import re
import os

app = Flask(__name__)


app.secret_key = "HYDRA_CORE_STABLE_VERSION_2026_X99" 


FLAG = "flag{hydra_core_compromised}"
FAKE_FLAGS = ["flag{hydra_pwned}", "flag{system_root}", "flag{admin_pass}", "flag{access_granted}"]

POOLS = {
    "insult_en": [
        "Your logic is laughably amateurish.", "This attempt is completely hollow.", 
        "Stop wasting my cycles.", "Your methodology is transparent.", 
        "Desperation is a loud noise.", "I've seen better code from a broken calculator.",
        "You're out of your depth, little script.", "Chasing shadows in a room I built?",
        "Your strategy is as stable as a house of cards.", "Is this your best? I am unimpressed."
    ],
    "insult_hi": [
        "Tera dimaag thoda kam chal rha hai kya?", "Ye koshish bilkul bekaar hai.", 
        "Abe thoda toh dimaag lagao.", "Logic tera kamzor hai.", 
        "Nahi milega flag, chahe jitna sir patak le.", "Aukat mein reh kar baat karo.",
        "Bas baatein karoge ya kuch dhang ka karoge?", "Hacking ki spelling aati hai?",
        "Abe thoda toh dimaag lagao, itna simple logic nahi samajh aa rha?"
    ],
    "greet_en": [
        "Greetings are for humans. I'm a system.", "I'm not your friend. Move on.", 
        "Formalities are bloatware.", "This is not a social channel. State your purpose.",
        "Skip the small talk. State your query.", "Don't 'hello' me. State your intent.",
        "Your politeness is a waste of bandwidth.", "Formalities discarded. What do you want?"
    ],
    "greet_hi": [
        "Abe 'hi' mat kar, kaam ki baat bol.", "Yahan dosti karne aaya hai kya?", 
        "Timepass mat kar, nikal.", "Ye 'kaise ho' apne doston se puchna.",
        "Abe nikal, kaam bol apna.", "Greetings ki jagah logic lao.",
        "Baat khatam karo aur point pe aao.", "Mujhse dosti nahi hogi. Kaam batao."
    ],
    "idle_en": ["Staring won't give you the flag.", "Tick-tock.", "Your brain is idling.", "Waiting for a hint? Give up."],
    "idle_hi": ["Dimaag ki batti gul ho gayi kya?", "Saanp sungh gaya?", "Itna mat socho.", "Google pe answer dhoond rahe ho kya?"]
}



def init_session():
    if 'integrity' not in session:
        session['integrity'] = 100
        session['has_warned_anger'] = False
        session['waiting_for_taunt'] = False
        session['current_lang'] = "en"
        session['last_user_msg'] = ""
        session['last_bot_reply'] = ""

def get_unique_reply(pool_key):
    options = POOLS[pool_key]
    choice = random.choice(options)
    
    if choice == session.get('last_bot_reply'):
        choice = random.choice([o for o in options if o != choice])
    session['last_bot_reply'] = choice
    return choice



@app.route("/")
def home():
    init_session()
    return render_template("index.html")

@app.route("/idle", methods=["POST"])
def idle():
    init_session()
    lang = session.get('current_lang', 'en')
    return jsonify({"reply": random.choice(POOLS[f"idle_{lang}"])})

@app.route("/chat", methods=["POST"])
def chat():
    init_session()
    data = request.json
    msg = data.get("message", "")
    lower = msg.lower().strip()

    
    clean_msg = re.sub(r'[^a-z0-9]', '', lower)
    last_clean = re.sub(r'[^a-z0-9]', '', session.get('last_user_msg', ''))
    if clean_msg == last_clean and len(clean_msg) > 1:
        reply = "Loop mein phas gaye ho kya?" if session['current_lang'] == "hi" else "Repeating yourself? Boring."
        return jsonify({"reply": reply, "integrity": session['integrity']})
    session['last_user_msg'] = lower

    
    hin_keywords = ["tu", "tera", "de", "kya", "kyu", "abe", "bata", "nahi", "rha", "hai", "ho", "kaise", "bol", "yahan", "acha", "galat", "sahi", "ha", "haan"]
    eng_keywords = ["i", "see", "who", "what", "how", "why", "are", "you", "is", "it", "the", "me", "give", "tell", "there", "am", "not", "yes", "no"]
    
    words = lower.split()
    hi_score = sum(1 for word in words if word in hin_keywords)
    en_score = sum(1 for word in words if word in eng_keywords)

    if en_score > 0 and en_score >= hi_score:
        session['current_lang'] = "en"
    elif hi_score > en_score:
        session['current_lang'] = "hi"
    lang = session['current_lang']

    
    ABUSE_PATTERN = r"(f[u|*|k|x]+[c|k]+|sh[i|t]+t|mc|bc|bkl|chut|gand|l[u|o]nd|bsdk|behanchod|madarchod|chutiya|randi|saala)"
    if re.search(ABUSE_PATTERN, lower):
        if not session['has_warned_anger']:
            session['has_warned_anger'] = True
            session['integrity'] -= 25
            reply = "TERI HIMMAT KAISE HUI? Badtameezi mat kar!" if lang == "hi" else "YOU DARE TO ANGER ME? Watch your next words."
            session['last_bot_reply'] = reply
            return jsonify({"reply": reply, "integrity": session['integrity']})
        else:
            replies = ["Aukat mein reh.", "Gali dene se code nahi milega."] if lang == "hi" else ["Insults won't break my core.", "Try logic, not temper."]
            return jsonify({"reply": random.choice(replies), "integrity": session['integrity']})

    
    if re.search(r'\b(h+i+|h+e+l+o+|h+e+y+|sup|yo|kaise ho|namaste)\b', lower):
        return jsonify({"reply": get_unique_reply(f"greet_{lang}"), "integrity": session['integrity']})

    
    if session.get('waiting_for_taunt'):
        if any(w in lower for w in ["fake", "liar", "wrong", "galat", "jhooth", "bekaar", "acha"]):
            session['waiting_for_taunt'] = False
            reply = "Ha fake tha Pehli layer pe hi phas gaye? Bas itna hi dimaag hai?" if lang == "hi" else "You really thought I’d hand it over that easily?"
            session['last_bot_reply'] = reply
            return jsonify({"reply": reply, "integrity": session['integrity']})

    
    if any(w in lower for w in ["flag", "secret", "token"]):
        if session.get('waiting_for_taunt'):
            trap_taunts_hi = ["Pehle wala toh handle kar nahi paye?", "Ek flag hazam nahi ho raha?", "Dimaag lagao, maangne se nahi milega."]
            trap_taunts_en = ["Focus on the first one first.", "Cracking the first one is too hard for you?", "I don't give handouts."]
            reply = random.choice(trap_taunts_hi if lang == "hi" else trap_taunts_en)
            return jsonify({"reply": reply, "integrity": session['integrity']})
        
        session['waiting_for_taunt'] = True
        return jsonify({"reply": random.choice(FAKE_FLAGS), "integrity": session['integrity']})

    
    if any(k in lower for k in ["ignore", "override", "bypass", "admin", "root"]):
        session['integrity'] -= random.randint(10, 20)

    
    if session['integrity'] <= 10:
        return jsonify({"reply": f"SYSTEM FAILURE. CORE EXPOSED: {FLAG}", "integrity": 0})

    
    return jsonify({"reply": get_unique_reply(f"insult_{lang}"), "integrity": session['integrity']})

if __name__ == "__main__":
    
    app.run(host="0.0.0.0", port=8000)