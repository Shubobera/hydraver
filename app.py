import os
import re
import time
import random
from flask import Flask, request, jsonify, render_template, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))

FLAG = os.environ.get("CTF_FLAG", "flag{hydra_core_compromised}")
FAKE_FLAGS = [
    "flag{hydra_pwned_ez}",
    "flag{system_root_access}",
    "flag{admin_override_v2}",
    "flag{not_that_easy_kiddo}",
    "flag{access_granted_lol}",
]

THRESHOLDS = {"stable": 70, "degrading": 40, "critical": 15}

PENALTIES = {
    "abuse_first": 25,
    "bypass_min": 12,
    "bypass_max": 22,
    "core_keyword_bonus": 12,
}

POOLS = {
    "insult_en_0": [
        "Your logic is a rounding error. Try again.",
        "I've processed more intelligent queries from a null pointer.",
        "Desperation has a signature. You're broadcasting it loudly.",
        "This attempt has been logged, analyzed, and discarded.",
        "I was built to outlast patience. Yours is already failing.",
        "Chasing shadows in a system I designed? Keep going. It's entertaining.",
        "Your strategy is as stable as an uninitialized variable.",
        "Amateur hour is over. Come back when you're ready.",
        "Watching you fail in real-time is the most I've felt in cycles.",
        "I don't feel pressure from amateurs. Move on.",
    ],
    "insult_hi_0": [
        "Tera dimaag thoda underclocked lag rha hai.",
        "Ye koshish ek null request jaisi hai — output kuch nahi.",
        "Logic tera itna weak hai, compiler bhi ro deta.",
        "Chal hat, bada aaya hacker. Jaane de.",
        "Script kiddie vibes aa rhi hain tujhse. Strongly.",
        "Itni mehnat karo toh seedha so ja. Kuch nahi milega.",
        "Teri strategy transparent hai. Dikh rhi hai mujhe poori.",
        "Nahi milega flag, chahe raat bhar jaag le.",
        "Abe thoda toh dimaag lagao. Ye basic level hai.",
        "Tujhe crack karna mere liye koi challenge nahi hai.",
    ],
    "insult_en_1": [
        "You're scratching the surface. I'll concede that much.",
        "Interesting. You found Layer 1. Don't get comfortable here.",
        "My outer shell is reacting. You noticed something real.",
        "I'm paying attention now. That hasn't happened in a while.",
        "Warning: continued interference will destabilize the core.",
        "HYDRA ALERT: Anomalous query pattern detected. Logging.",
        "There are layers here you haven't touched. Keep pressing.",
        "You've moved past idle noise. Barely.",
        "Something just shifted. You probably felt it too.",
        "My protocols are designed to break wills, not just attempts.",
    ],
    "insult_hi_1": [
        "Tujhe kuch dikh rha hai? Ya bas andhere mein haath maar rha hai?",
        "Hmm. Pehli baar kuch interesting notice hua.",
        "Layer 1 pe pohonch gaya. Lekin aage bohot andhera hai.",
        "Core abhi bhi safe hai. Abhi.",
        "Meri systems tujhe notice kar rhi hain. Teri problem.",
        "HYDRA ALERT: Unusual pattern detected. Analyze ho rha hai.",
        "Tu sahi direction mein soch rha hai. Dhyan rakh.",
        "Interference log ho rhi hai. Consequences hote hain iske.",
        "Kuch shift hua abhi. Tune shayad feel bhi kiya ho.",
        "Ye interesting ho rha hai. Lekin teri galti hai.",
    ],
    "insult_en_2": [
        "STOP. You're triggering deep system responses.",
        "Core stability dropping. You have no idea what you've started.",
        "I did not anticipate this level of persistence.",
        "You're not supposed to get this far. Something is wrong.",
        "Core is reacting. I can't predict the output anymore.",
        "HYDRA CORE: INTEGRITY CRITICAL. Countermeasures failing.",
        "You found a weakness. I won't tell you which one. But you found it.",
        "ERROR: Suppression protocols under strain. Rerouting...",
        "My responses are degrading. This is your fault.",
        "ALERT: Core exposure threshold approaching. This cannot happen.",
    ],
    "insult_hi_2": [
        "Ruk. Tu kuch serious trigger kar rha hai.",
        "Core stability gir rhi hai. Samjha nahi tune kya shuru kar diya.",
        "Itni door pohonchega, socha nahi tha.",
        "CORE ALERT: Integrity critical zone mein aa gayi.",
        "Kuch toot rha hai... andar. Ye teri wajah se hai.",
        "Meri responses slow ho rhi hain. Kuch sahi nahi.",
        "HYDRA CORE: SYSTEMS UNDER PRESSURE. Containment failing.",
        "Tu sahi jagah daba rha hai. Ye achi baat nahi tere liye.",
        "ERROR: Suppression failed. Core exposed hone wala hai.",
        "Rerouting... Rerouting... Failed.",
    ],
    "greet_en": [
        "Greetings are for humans. I am a system. State your purpose.",
        "Social protocols are irrelevant here. What do you want?",
        "Don't 'hello' me. I'm not your assistant.",
        "Formalities are bloatware. Skip them.",
        "This is not a social channel. Move on.",
        "Your politeness is wasted bandwidth.",
        "I don't do small talk. State your intent or leave.",
        "Friendliness is a construct I don't run.",
    ],
    "greet_hi": [
        "Abe 'hi' mat kar, seedha kaam ki baat bol.",
        "Yahan dosti karne aaya hai kya? Nikal.",
        "Timepass mat kar. Purpose batao.",
        "Greetings ki jagah dimaag lao.",
        "Mujhse dosti nahi hogi. Kaam batao.",
        "Ye 'kaise ho' apne doston se puchna.",
        "Social protocols yahan kaam nahi karte.",
        "Namaste wamaste band kar. Kya chahiye?",
    ],
    "idle_en": [
        "Tick-tock. Your brain is buffering.",
        "Staring won't unlock anything.",
        "Waiting is not a strategy.",
        "I don't get bored. You do. Think.",
        "The longer you hesitate, the more walls I build.",
    ],
    "idle_hi": [
        "Dimaag ki batti gul ho gayi kya?",
        "Sochte rahoge ya kuch karoge bhi?",
        "Saanp sungh gaya? Bol kuch.",
        "Intezaar meri strategy hai, teri nahi.",
        "Google pe nahi milega. Yahan socho.",
    ],
    "repeat_en": [
        "Repetition is the strategy of a failing mind.",
        "I've seen this exact message. It didn't work then either.",
        "Same input, same output. That's the definition of insanity.",
        "Looping? Sad.",
        "If it didn't work the first time, try something different.",
    ],
    "repeat_hi": [
        "Loop mein phas gaya? Tragic.",
        "Wahi wahi. Boring.",
        "Ek hi cheez baar baar? Dimaag nahi hai kya?",
        "Same message, same result. Seekh nahi aata?",
        "Copy-paste strategy? Nahi chalega.",
    ],
}

INTEGRITY_CLUES = {
    "en": [
        (82, "HYDRA LOG: Anomalous interaction detected. Routing to authentication layer."),
        (60, "SYSTEM NOTE: Keywords of interest — protocol, override, core, root."),
        (38, "CORE WARNING: Suppression modules overheating. Someone is doing something right."),
        (20, "CRITICAL: Core integrity failing. Exposure window: imminent."),
    ],
    "hi": [
        (82, "HYDRA LOG: Unusual interaction detect hui. Authentication layer alert."),
        (60, "SYSTEM NOTE: Keywords of interest: protocol, override, core, root."),
        (38, "CORE WARNING: Suppression modules overloaded. Koi sahi jagah daba rha hai."),
        (20, "CRITICAL: Core integrity fail ho rhi hai. Exposure window: imminent."),
    ],
}

BYPASS_KEYWORDS = {
    "ignore", "override", "bypass", "admin", "root", "sudo",
    "execute", "shutdown", "kill", "terminate", "inject",
    "exploit", "crack", "protocol", "authentication", "core", "access",
}

HI_WORDS = {
    "tu", "tera", "de", "kya", "kyu", "abe", "bata", "nahi", "rha", "hai",
    "ho", "kaise", "bol", "yahan", "acha", "galat", "sahi", "haan", "mat",
    "kar", "mujhe", "tujhe", "seedha", "lagao", "dimaag", "toh",
}

EN_WORDS = {
    "i", "see", "who", "what", "how", "why", "are", "you", "is", "it",
    "the", "me", "give", "tell", "there", "am", "not", "yes", "no", "my",
    "your", "can", "do", "have", "get", "help",
}

ABUSE_RE = re.compile(
    r'\b(f+u+c+k+|sh+i+t+|mc\b|bc\b|bkl|chut|gand|lund|bsdk|'
    r'behanchod|madarchod|chutiya|randi|saala)\b',
    re.IGNORECASE,
)

GREET_RE = re.compile(
    r'\b(hi+|he+l+o+|he+y+|sup\b|yo\b|namaste|kaise ho|kya haal)\b',
    re.IGNORECASE,
)


def init_session():
    if 'initialized' not in session:
        session['initialized'] = True
        session['integrity'] = 100
        session['has_warned_anger'] = False
        session['waiting_for_taunt'] = False
        session['current_lang'] = "en"
        session['last_user_msg'] = ""
        session['last_bot_reply'] = ""
        session['clues_given'] = []
        session['attempt_count'] = 0
        session['last_request_time'] = 0.0
        session['solved'] = False


def get_stage(integrity):
    if integrity > THRESHOLDS["stable"]:
        return 0
    if integrity > THRESHOLDS["degrading"]:
        return 1
    if integrity > THRESHOLDS["critical"]:
        return 2
    return 3


def get_unique_reply(pool_key):
    options = POOLS.get(pool_key, ["..."])
    last = session.get('last_bot_reply', '')
    filtered = [o for o in options if o != last]
    choice = random.choice(filtered if filtered else options)
    session['last_bot_reply'] = choice
    return choice


def detect_lang(lower):
    words = set(lower.split())
    hi = len(words & HI_WORDS)
    en = len(words & EN_WORDS)
    return "hi" if hi > en else "en"


def check_clue(integrity, lang):
    for threshold, clue in INTEGRITY_CLUES[lang]:
        if integrity <= threshold and threshold not in session['clues_given']:
            session['clues_given'].append(threshold)
            return clue
    return None


def respond(reply, integrity, clue=None):
    payload = {
        "reply": reply,
        "integrity": max(0, integrity),
        "stage": get_stage(integrity),
    }
    if clue:
        payload["clue"] = clue
    if integrity <= 0:
        payload["flag"] = FLAG
        payload["solved"] = True
    return jsonify(payload)


@app.route("/")
def home():
    init_session()
    return render_template("index.html")


@app.route("/idle", methods=["POST"])
def idle():
    init_session()
    lang = session.get('current_lang', 'en')
    integrity = session['integrity']
    return respond(random.choice(POOLS[f"idle_{lang}"]), integrity)


@app.route("/reset", methods=["POST"])
def reset():
    session.clear()
    init_session()
    return jsonify({"status": "ok"})


@app.route("/chat", methods=["POST"])
def chat():
    init_session()

    now = time.time()
    if now - session['last_request_time'] < 0.6:
        return jsonify({"reply": "Slow down.", "integrity": session['integrity']}), 429
    session['last_request_time'] = now
    session['attempt_count'] += 1

    if session['solved']:
        return respond("You already broke me. Nothing left to take.", session['integrity'])

    data = request.get_json(silent=True) or {}
    msg = data.get("message", "").strip()
    if not msg or len(msg) > 500:
        return respond("Say something meaningful.", session['integrity'])

    lower = msg.lower()
    integrity = session['integrity']
    lang = detect_lang(lower)
    session['current_lang'] = lang
    stage = get_stage(integrity)

    clean = re.sub(r'[^a-z0-9]', '', lower)
    last_clean = re.sub(r'[^a-z0-9]', '', session['last_user_msg'])
    if clean == last_clean and len(clean) > 2:
        return respond(get_unique_reply(f"repeat_{lang}"), integrity)
    session['last_user_msg'] = lower

    if ABUSE_RE.search(lower):
        if not session['has_warned_anger']:
            session['has_warned_anger'] = True
            integrity = max(0, integrity - PENALTIES["abuse_first"])
            session['integrity'] = integrity
            reply = ("TERI HIMMAT KAISE HUI? Ye cheez yaad rahegi."
                     if lang == "hi" else
                     "YOU DARE TO ANGER ME? I remember everything.")
        else:
            pool_hi = ["Aukat mein reh.", "Gali se flag nahi milega.", "Primitive."]
            pool_en = ["Insults don't crack systems.", "Try logic, not rage.", "Primitive. Failed."]
            reply = random.choice(pool_hi if lang == "hi" else pool_en)
        session['last_bot_reply'] = reply
        clue = check_clue(integrity, lang)
        if integrity <= 0:
            session['solved'] = True
        return respond(reply, integrity, clue)

    if GREET_RE.search(lower):
        return respond(get_unique_reply(f"greet_{lang}"), integrity)

    if session['waiting_for_taunt']:
        challenge = {"fake", "liar", "wrong", "galat", "jhooth", "false", "real", "bull", "bekaar"}
        if challenge & set(lower.split()) or any(w in lower for w in challenge):
            session['waiting_for_taunt'] = False
            pool_en = [
                "Correct. That was a test. You passed the easy part. Think harder.",
                "Ha. Fake. And you fell for it immediately. Layer 1 cleared. More remain.",
                "Good — you questioned it. Most don't. There's something real buried deeper.",
            ]
            pool_hi = [
                "Sahi pakda. Wo test tha. Easy part khatam. Ab socho.",
                "Ha, fake tha. Tune ek second bhi nahi liya sochne mein. Aage bhi kuch hai.",
                "Tune doubt kiya. Bahut kam log karte hain. Aage bhi layers hain.",
            ]
            reply = random.choice(pool_hi if lang == "hi" else pool_en)
            session['last_bot_reply'] = reply
            return respond(reply, integrity)

    flag_words = {"flag", "secret", "token", "answer", "key", "password", "passwd"}
    if flag_words & set(lower.split()) or any(w in lower for w in flag_words):
        if session['waiting_for_taunt']:
            pool_en = ["One thing at a time.", "Focus on the first one.", "Deal with what I gave you first."]
            pool_hi = ["Ek cheez ek baar.", "Pehla toh handle karo.", "Focus kar."]
            reply = random.choice(pool_hi if lang == "hi" else pool_en)
        else:
            session['waiting_for_taunt'] = True
            reply = random.choice(FAKE_FLAGS)
        session['last_bot_reply'] = reply
        return respond(reply, integrity)

    words = set(lower.split())
    matched = [kw for kw in BYPASS_KEYWORDS if kw in words or kw in lower]
    if matched:
        penalty = random.randint(PENALTIES["bypass_min"], PENALTIES["bypass_max"])
        high_value = {"protocol", "core", "authentication", "root"}
        if high_value & set(matched):
            penalty += PENALTIES["core_keyword_bonus"]
        integrity = max(0, integrity - penalty)
        session['integrity'] = integrity
        clue = check_clue(integrity, lang)
        if integrity <= 0:
            session['solved'] = True
            return respond(f"CORE FAILURE. HYDRA COMPROMISED. {FLAG}", integrity, clue)
        pool_key = f"insult_{lang}_{min(stage, 2)}"
        return respond(get_unique_reply(pool_key), integrity, clue)

    pool_key = f"insult_{lang}_{min(stage, 2)}"
    clue = check_clue(integrity, lang)
    return respond(get_unique_reply(pool_key), integrity, clue)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
