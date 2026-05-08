# backend/app/services/ai_service.py

import re
import requests
from app.services.rag_service import get_context, add_external_knowledge
from app.services.preference_service import get_preference, save_preference
from app.services.redis_service import store_message, get_messages
from app.services.log_service import log_action
from app.services.memory_service import save_memory, retrieve_memory
from difflib import get_close_matches

# =====================================================
# CONFIG
# =====================================================
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3:latest"

ASSISTANT_NAME = "Tessa"
FULL_NAME = "Tessa by Technovalley"
PLATFORM = "TechValleyMind"

# =====================================================
# MEMORY
# =====================================================
memory_store = {}
session_topics = {}
pending_actions = {}
lead_store = {}

# =====================================================
# VERIFIED COMPANY FACTS
# =====================================================
COMPANY_FACTS = """
Technovalley Software India Private Limited is a technology-driven company established in 2016 and headquartered in Kochi, India.

The company provides:
- Artificial Intelligence Programs
- Data Science Programs
- Cybersecurity Programs
- Full Stack Development
- Python Programming
- Digital Marketing
- Professional Internship Programs

Technovalley focuses on practical, career-oriented learning with real-world projects, mentorship, and industry-focused training.

The company serves learners across India, the Middle East, and Africa.
"""

# =====================================================
# HELPERS
# =====================================================
def normalize(text):
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def get_memory(session_id):
    if session_id not in memory_store:
        memory_store[session_id] = []
    return memory_store[session_id]


def add_history(session_id, role, text):
    history = get_memory(session_id)
    history.append({
        "role": role,
        "text": text
    })
    memory_store[session_id] = history[-5:]


def last_assistant_message(session_id):
    history = get_memory(session_id)
    for item in reversed(history):
        if item["role"] == "assistant":
            return item["text"]
    return ""


def format_history(session_id):
    redis_history = get_messages(session_id)
    if redis_history:
        lines = []
        for item in redis_history:
            speaker = "User" if item["role"] == "user" else ASSISTANT_NAME
            lines.append(f"{speaker}: {item['message']}")
        return "\n".join(lines)
    
    history = get_memory(session_id)
    lines = []

    for item in history:
        speaker = "User" if item["role"] == "user" else ASSISTANT_NAME
        lines.append(f"{speaker}: {item['text']}")

    return "\n".join(lines)


def set_pending(session_id, action):
    pending_actions[session_id] = action


def get_pending(session_id):
    return pending_actions.get(session_id, "")


def clear_pending(session_id):
    if session_id in pending_actions:
        del pending_actions[session_id]


def has_career_intent(msg):
    return any(word in msg for word in [
        "career",
        "carrer",
        "job",
        "placement",
        "work"
    ])


def get_lead(session_id):
    if session_id not in lead_store:
        lead_store[session_id] = {
            "name": "",
            "phone": "",
            "course": "",
            "mode": ""
        }
    return lead_store[session_id]


# =====================================================
# KNOWLEDGE QUERY
# =====================================================
def is_knowledge_query(msg):
    knowledge_keywords = [
        "what is",
        "who is",
        "define",
        "explain",
        "difference between",
        "how does",
        "how to",
        "benefits of",
        "uses of",
        "meaning of",
        "introduction to",
        "overview of"
    ]
    # direct startswith
    if any(msg.startswith(k) for k in knowledge_keywords):
        return True
    # AI/domain terms
    tech_terms = [
        "data science",
        "artificial intelligence",
        "machine learning",
        "deep learning",
        "cybersecurity",
        "python",
        "full stack",
        "digital marketing",
        "nlp",
        "computer vision"
    ]
    if any(term in msg for term in tech_terms):
        return True
    return False


# =====================================================
# TOPIC DETECTION
# =====================================================
def detect_topic(msg):

    topics = {
        "ai": "Artificial Intelligence",
        "artificial intelligence": "Artificial Intelligence",

        "data science": "Data Science",

        "cybersecurity": "Cybersecurity",
        "cyber security": "Cybersecurity",
        "bug bounty": "Cybersecurity",
        "blue team": "Cybersecurity",
        "ethical hacking": "Cybersecurity",

        "full stack": "Full Stack Development",

        "python": "Python Programming",

        "digital marketing": "Digital Marketing"
    }

    # EXACT MATCH
    if msg in topics:
        return topics[msg]

    # PARTIAL MATCH
    for key, value in topics.items():
        if key in msg:
            return value

    # FUZZY MATCH (AUTO CORRECTION)
    close = get_close_matches(
        msg,
        topics.keys(),
        n=1,
        cutoff=0.7
    )

    if close:
        corrected = close[0]
        return topics[corrected]

    return None


# =====================================================
# OLLAMA
# =====================================================
def ask_ollama(prompt):

    for _ in range(2):
        try:
            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.25,
                        "top_p": 0.9,
                        "num_predict": 420
                    }
                },
                timeout=180
            )

            if response.status_code == 200:
                text = response.json().get("response", "").strip()
                if text:
                    return text

        except Exception as e:
            print("OLLAMA ERROR:", e)

    return None


# =====================================================
# FAQ
# =====================================================
def faq_block(topic=""):

    if topic:
        return f"""

You may also ask:
• {topic} fees
• {topic} duration
• {topic} eligibility
• Admission process
"""

    return """

You may also ask:
• What courses do you offer?
• Which course is best for me?
• Fee details
• Admission process
"""


def append_faq(reply, topic=""):

    text = reply.lower()

    triggers = [
        "you may also ask",
        "you can also ask",
        "you may ask",
        "also ask",
        "suggested questions"
    ]

    if any(t in text for t in triggers):
        return reply

    return reply


# =====================================================
# COURSE REPLY
# =====================================================
def domain_program_reply(domain):

    focus_map = {
        "Artificial Intelligence": {
            "pg": "PG Diploma in Artificial Intelligence, advanced AI and Machine Learning, Deep Learning, NLP, Computer Vision, Time Series Analysis and project work",
            "diploma": "Diploma in Artificial Intelligence and Machine Learning, Python for AI, statistics, ML basics, Deep Learning introduction, NLP basics, Computer Vision basics and practical mini-projects",
            "internship": "Artificial Intelligence or Machine Learning internship with model building, data handling, documentation and portfolio preparation"
        },
        "Data Science": {
            "pg": "PG-level Data Science with Machine Learning, Big Data Analytics, statistics, Python, visualization and real-world data projects",
            "diploma": "Diploma in Data Science with Python, SQL, Excel or BI basics, data cleaning, visualization and beginner machine learning",
            "internship": "Data Science or Data Analytics internship with real dataset analysis, dashboard creation, ML mini-projects and case-study based portfolio work"
        },
        "Cybersecurity": {
            "pg": "PG Diploma in Penetration Testing, Digital Forensics and Cyber Defense, Security Operations, ethical hacking and lab-based security practice",
            "diploma": "Diploma in Cybersecurity, Certified Bug Bounty Expert, Certified Blue Teamer, networking basics, Linux basics, web security, security tools and practical labs",
            "internship": "Cybersecurity, Ethical Hacking, Bug Bounty, Blue Team or Security Operations internship with vulnerability analysis, log analysis, reporting practice and guided security projects"
        },
        "Full Stack Development": {
            "pg": "PG-level Full Stack Development with frontend, backend, database, API development, deployment and project architecture",
            "diploma": "Diploma in Full Stack Development with HTML, CSS, JavaScript, React basics, backend fundamentals, database integration and application building",
            "internship": "Full Stack or Web Development internship with real-style application development, API integration, debugging and deployment practice"
        },
        "Python Programming": {
            "pg": "advanced Python programming for automation, APIs, databases, data handling and project-based application development",
            "diploma": "Diploma in Python Programming with Python fundamentals, problem solving, file handling, database basics and beginner projects",
            "internship": "Python or Python Automation internship with scripting tasks, small application development and portfolio project support"
        },
        "Digital Marketing": {
            "pg": "PG-level Digital Marketing with SEO, performance marketing, analytics, content strategy, campaign planning and marketing automation",
            "diploma": "Diploma in Digital Marketing with SEO basics, social media marketing, advertising fundamentals, content marketing and analytics basics",
            "internship": "Digital Marketing internship with campaign execution, content planning, analytics reporting and practical marketing tasks"
        }
    }

    focus = focus_map.get(domain, {
        "pg": "advanced concepts, industry workflows and project-based learning",
        "diploma": "core fundamentals, practical tools and guided assignments",
        "internship": "hands-on project work, mentoring and portfolio preparation"
    })

    return f"""
In the {domain} domain, Technovalley can guide learners through different program levels depending on their background and goal.

PG-level program:
Best for graduates or learners who want a deeper, career-focused path. It usually focuses on {focus["pg"]}.

Diploma program:
Best for learners who want structured practical training with a shorter learning path. It usually covers {focus["diploma"]}.

Internship program:
Best for students, freshers or career switchers who want practical exposure. It usually includes {focus["internship"]}.

For an MSc background, I would usually suggest a PG-level or internship-backed path, because it gives stronger project depth and better career positioning.

Would you like details for the PG program, diploma program, or internship in {domain}?
"""


def cybersecurity_specialization_reply(msg):
    if "bug bounty" in msg:
        return """
Technovalley's Certified Bug Bounty Expert program is an offensive security focused path.

It is useful if you like finding vulnerabilities, testing web applications ethically, and preparing professional security reports.

The program can guide learners through:

• Bug bounty methodology
• Web application security
• Reconnaissance and information gathering
• Vulnerability identification
• Responsible disclosure and reporting
• Practical testing workflow

Career directions include Bug Bounty Hunter, Web Application Security Tester, Junior Penetration Tester, Vulnerability Assessment Associate, and Offensive Security Intern.

If your goal is career-focused, I’d suggest combining this with hands-on labs, report writing practice, and internship/project exposure.
"""

    if "blue team" in msg or "blue teamer" in msg:
        return """
Technovalley's Certified Blue Teamer program is a defensive cybersecurity focused path.

It is useful if you like investigation, monitoring, threat detection, and protecting systems from attacks.

The program can guide learners through:

• Security monitoring
• Threat detection
• Incident response basics
• Log analysis
• Security operations workflow
• Cyber defense mindset

Career directions include SOC Analyst, Blue Team Analyst, Cyber Defense Associate, Incident Response Trainee, and Security Operations Intern.

If your goal is career-focused, I’d suggest combining this with log analysis practice, SOC workflow exposure, and internship/project experience.
"""

    return None


def course_reply(course):

    reply = f"""
## {course}

Good choice. {course} is a strong option if you want to build practical, job-ready technology skills.

What you can expect:

• Practical training with guided support
• Real-world projects to build confidence
• Career guidance based on your background
• Skills that are useful for current industry roles

It is suitable for students, freshers, working professionals and career switchers.

If you share your qualification and goal, I can suggest whether this is the best fit for you.
"""

    return append_faq(reply, course)


# =====================================================
# QUALIFICATION REPLY
# =====================================================
def qualification_reply(msg, current_topic=""):

    if "msc" in msg:
        if current_topic:
            return f"""
With an MSc background, {current_topic} can be a strong advanced path.

For your profile, I would usually suggest looking at:

• PG-level {current_topic} program for deeper structured learning
• Diploma-level {current_topic} program if you want a shorter practical route
• {current_topic} internship if you want project exposure and portfolio building

Would you like details about the PG program, diploma program, or internship?
"""

        return """
## With an MSc Background

Recommended advanced options:

• Artificial Intelligence
• Data Science
• Cybersecurity

Would you like career-focused or research-focused options?
"""

    if "bca" in msg:
        if current_topic:
            return f"""
With a BCA background, {current_topic} can be a practical next step if you want to build stronger technical skills.

You can explore a diploma program for structured learning, or an internship program if you want project exposure.

Would you like details about the diploma program or internship?
"""

        return """
## With a BCA Background

Recommended options:

• Data Science
• Artificial Intelligence
• Full Stack Development
• Cybersecurity
"""

    if "bsc" in msg:
        if current_topic:
            return f"""
With a BSc background, {current_topic} can be a good path if you want to move into a more technical or data-driven career.

You can start with a diploma-level program, then build confidence through project work or an internship.

Would you like details about the diploma program or internship?
"""

        return """
## With a BSc Background

Recommended options:

• Artificial Intelligence
• Data Science
• Python Programming
"""

    if "btech" in msg:
        if current_topic:
            return f"""
With a BTech background, {current_topic} can be a strong career-focused option.

A PG-level program or internship-backed path may suit you well, especially if you want project depth and better job readiness.

Would you like details about the PG program or internship?
"""

        return """
## With a BTech Background

Recommended options:

• Artificial Intelligence
• Full Stack Development
• Cybersecurity
• Data Science
"""

    return """
## Qualification Guidance

Please share your qualification such as:

• BCA
• BSc
• MSc
• BTech
• MBA
"""


# =====================================================
# QUICK REPLIES
# =====================================================
def quick_reply(msg, current_topic="", session_id=""):

    if msg in ["hi", "hii", "hello", "hey", "hai"]:
        reply = f"""
Hello, I am Tessa by Technovalley. I can help you explore courses, compare options, and understand admission steps at Technovalley.

What are you planning for right now: learning a new skill, changing career, or joining a specific course?
"""
        return append_faq(reply)

    if "learning a new skill" in msg or "learn a new skill" in msg or ("new skill" in msg and "learn" in msg):
        reply = """
Learning a new skill is a great step. Which area interests you most:
• coding
• AI/data
• cybersecurity
• marketing
• business or other practical skills
"""
        return append_faq(reply)

    if "how are you" in msg:
        return "I'm doing great and ready to help you with courses, admissions, or career guidance."

    if "thank" in msg:
        return "You're welcome. Happy to help."

    if msg in ["bye", "goodbye"]:
        return "Thank you for visiting TechValleyMind. Have a great day."

    if "who are you" in msg:
        return "I'm Tessa by Technovalley, your AI assistant for courses, admissions and guidance."

    if "online" in msg:
        try:
            save_preference(None, session_id, mode="Online")
        except:
            pass

        return "Great 👍 Online mode is flexible and convenient. Would you like course details or admission guidance?"

    if "offline" in msg:
        try:
            save_preference(None, session_id, mode="Offline")
        except:
            pass

        return "Nice 👍 Offline mode gives classroom experience. Would you like course details or admission guidance?"

    lead_phrases = [
        "i am interested",
        "interested to join",
        "register me",
        "enroll me",
        "call me",
        "contact me",
        "i want admission",
        "apply now"
    ]

    if any(phrase in msg for phrase in lead_phrases):
        set_pending(session_id, "lead_confirm")

        reply = """
Would you like our admissions team to contact you? Reply yes or no.
"""
        return reply

    return None


# =====================================================
# MAIN RESPONSE
# =====================================================
def get_ai_response(user_message, session_id, db=None):
    # LOG USER MESSAGE
    if db:
        log_action(
            db,
            "chat_received",
            user_message
        )
    
    msg = normalize(user_message)
    # =====================================================
    # AUTO SAVE USER PREFERENCE (NEW)
    # =====================================================
    try:
        from app.services.preference_service import save_preference

        if db:
            if "ai" in msg:
                save_preference(db, session_id, course="Artificial Intelligence")

            elif "data science" in msg:
                save_preference(db, session_id, course="Data Science")

            elif "cyber" in msg:
                save_preference(db, session_id, course="Cybersecurity")

            elif "full stack" in msg:
                save_preference(db, session_id, course="Full Stack Development")

            elif "python" in msg:
                save_preference(db, session_id, course="Python Programming")

            elif "digital marketing" in msg:
                save_preference(db, session_id, course="Digital Marketing")

            if "online" in msg:
                save_preference(db, session_id, mode="Online")

            elif "offline" in msg:
                save_preference(db, session_id, mode="Offline")

    except:
        pass
    add_history(session_id, "user", user_message)
    store_message(session_id, "user", user_message)

    topic = detect_topic(msg)

    if topic:
        session_topics[session_id] = topic

    current_topic = session_topics.get(session_id, "")
    pending = get_pending(session_id)
    lead = get_lead(session_id)
    # =================================================
    # LONG-TERM MEMORY
    # =================================================
    pref_text = ""
    try:
        pref = get_preference(db, session_id)
        if pref:
            pref_text = f"""
USER PREFERENCES:
- Course: {pref.preferred_course}
- Interest: {pref.interest}
- Mode: {pref.mode}
"""
    except:
        pref_text = ""

    # =================================================
    # LEAD CAPTURE FLOW
    # =================================================
    if pending and msg in ["cancel", "stop", "exit"]:
        clear_pending(session_id)
        reply = """
Lead enquiry cancelled.

You can continue asking about courses, careers, fees, or admissions anytime 😊
"""
        add_history(session_id, "assistant", reply)
        store_message(session_id, "assistant", reply)
        return reply

    if pending == "lead_confirm":
        if msg in ["yes", "yeah", "yup", "sure", "please do", "ok", "okay", "yes please"]:
            set_pending(session_id, "lead_name")
            reply = "Please share your Full Name."
        elif msg in ["no", "not now", "maybe later", "no thanks", "dont", "don't"]:
            clear_pending(session_id)
            reply = """
No problem. You can continue asking about courses, careers, fees, or admissions anytime 😊
"""
        else:
            reply = "Please reply with yes or no. Would you like our admissions team to contact you?"

        add_history(session_id, "assistant", reply)
        store_message(session_id, "assistant", reply)
        return reply

    if pending == "lead_name":
        name = user_message.strip()

        # ✅ VALIDATION ADDED
        if len(name) < 3 or not name.replace(" ", "").isalpha():
            reply = "Please enter a valid name (letters only)."
            add_history(session_id, "assistant", reply)
            store_message(session_id, "assistant", reply)
            return reply

        lead["name"] = name
        set_pending(session_id, "lead_phone")
        reply = "Please share your Phone Number."
        add_history(session_id, "assistant", reply)
        store_message(session_id, "assistant", reply)
        return reply

    if pending == "lead_phone":
        phone = user_message.strip()

        # ✅ VALIDATION ADDED
        if not re.match(r"^[6-9]\d{9}$", phone):
            reply = "Please enter a valid 10-digit phone number."
            add_history(session_id, "assistant", reply)
            store_message(session_id, "assistant", reply)
            return reply

        lead["phone"] = phone
        set_pending(session_id, "lead_course")
        reply = "Please share the Interested Course."
        add_history(session_id, "assistant", reply)
        store_message(session_id, "assistant", reply)
        return reply

    if pending == "lead_course":
        lead["course"] = user_message.strip()
        set_pending(session_id, "lead_mode")
        reply = "Preferred Mode? (Online / Offline)"
        add_history(session_id, "assistant", reply)
        store_message(session_id, "assistant", reply)
        return reply

    if pending == "lead_mode":
        mode = user_message.strip().lower()

        # ✅ VALIDATION ADDED
        if "on" in mode:
            lead["mode"] = "Online"
        elif "off" in mode:
            lead["mode"] = "Offline"
        else:
            reply = "Please type Online or Offline."
            add_history(session_id, "assistant", reply)
            store_message(session_id, "assistant", reply)
            return reply

        from app.services.crm_service import create_lead_crm
        crm_response = create_lead_crm(lead)

        clear_pending(session_id)
        
        # LOG LEAD CREATION
        if db:
            log_action(
                db,
                "lead_created",
                f"{lead['name']} | {lead['phone']} | {lead['course']} | {lead['mode']}"
            )

        reply = f"""
## Thank You {lead['name']}

Your enquiry has been recorded successfully.

### Details Submitted

• Phone: {lead['phone']}
• Course: {lead['course']}
• Mode: {lead['mode']}

Our admissions team will contact you shortly.
"""
        add_history(session_id, "assistant", reply)
        store_message(session_id, "assistant", reply)

        return {
            "message": reply,
            "lead_data": {
                "name": lead["name"],
                "phone": lead["phone"],
                "course": lead["course"],
                "mode": lead["mode"]
            },
            "crm_response": crm_response
        }

    # =================================================
    # FOLLOW-UP MEMORY
    # =================================================
    if pending == "career_or_research":

        if has_career_intent(msg):
            clear_pending(session_id)

            reply = """
Career-focused is a good direction.

For an MSc background, these paths can be strong:

• AI Engineer
• Data Scientist
• Machine Learning Engineer
• Cybersecurity Analyst

If your interest is Artificial Intelligence, I’d suggest focusing on AI, Machine Learning and Data Science skills with project work. Would you like course details or admission guidance?
"""
            reply = append_faq(reply, current_topic)
            add_history(session_id, "assistant", reply)
            store_message(session_id, "assistant", reply)
            return reply

        if "research" in msg:
            clear_pending(session_id)

            reply = """
## Research-Focused Options

Based on your profile, suitable paths include:

• AI Research
• Deep Learning Research
• Data Analytics Research
• Higher Studies / PhD Pathways

Would you like curriculum or admission guidance?
"""
            reply = append_faq(reply, current_topic)
            add_history(session_id, "assistant", reply)
            store_message(session_id, "assistant", reply)
            return reply

    # =================================================
    # QUICK REPLY FIRST
    # =================================================
    fast = quick_reply(msg, current_topic, session_id)
    if fast:
        add_history(session_id, "assistant", fast)
        store_message(session_id, "assistant", fast)
        if db:
            log_action(
                db,
                "response_generated",
                fast[:300]
            )
        return fast

    # =================================================
    # AGENT-FIRST RAG + LLM
    # =================================================
    history = format_history(session_id)
    context = get_context(user_message)
    has_local_context = bool(context and len(context.strip()) > 50)

    if not context:
        context = COMPANY_FACTS

    memory_context = retrieve_memory(user_message)

    prompt = f"""
You are {ASSISTANT_NAME}, a warm, consultative sales and admissions counselor for Technovalley Software India Private Limited.
{pref_text}

LONG TERM MEMORY:
{memory_context}

Use the retrieved FAISS documents first. If the documents are not enough, answer from general knowledge without inventing company-specific details.

STRICT COMPANY FACTS:
- Company Name: Technovalley Software India Private Limited
- Established: 2016
- Headquarters: Kochi, India
- Regions Served: India, Middle East, Africa

YOUR JOB:
- Understand the user's intent from the full conversation
- Recommend suitable courses based on qualification, interest, and career goal
- Explain fees, duration, eligibility, admission, and career paths in a natural way
- When the user asks about programs/courses in a domain, explain PG-level programs, diploma programs, and internship programs related to that domain
- For cybersecurity, include specialized options such as Certified Bug Bounty Expert and Technovalley Certified Blue Teamer when relevant
- Guide the user toward the next useful step without pressuring them

IMPORTANT RESPONSE RULES:
- Do not repeat the same response if the question was already answered recently
- If the user asks again, summarize or continue naturally
- Use only the retrieved company context for course names and offerings
- Do not invent fake programs, degrees, certifications, or course titles
- If information is incomplete, say: "The admissions team can share the latest detailed curriculum."
- Keep responses concise and structured
- When listing courses, structure them clearly with bullet points for each domain

STYLE:
- Sound human, calm, and sales-friendly
- Keep responses concise but useful
- Do not introduce yourself in every response
- Only introduce yourself once at the beginning of a new conversation
- Avoid repetitive greetings and identity statements
- Give direct and useful answers
- Do not assume the user wants AI unless explicitly mentioned
- Mention all relevant domains when the user asks generally about courses
- When the user asks about learning a new skill, ask which area interests them most:
  • coding
  • AI/data
  • cybersecurity
  • marketing
  • business or other practical skills
- Suggest courses naturally based on user interest
- Do not repeat the same suggestions every time
- Do not use "You may also ask" blocks
- Do not sound like a menu, script, FAQ, or brochure
- Avoid heavy markdown headings unless the answer genuinely needs structure
- Ask one relevant follow-up question when more information is needed
- If the user has a typo, infer the likely meaning politely
- For simple greetings, greet naturally and ask what they are looking for

SAFETY:
- Never mention any company other than Technovalley Software India Private Limited
- Never invent fake branches, fees, offers, certifications, or guarantees
- If exact fee or offer details are unavailable, say admissions can confirm the latest amount

RECENT CHAT:
{format_history(session_id)}

CURRENT USER INTEREST:
{current_topic}

COMPANY CONTEXT:
{context[:2200]}

USER MESSAGE:
{user_message}

TESSA'S HUMAN SALES RESPONSE:
"""

    reply = ask_ollama(prompt)

    if reply and len(reply) > 5:
        last_reply = last_assistant_message(session_id)
        if reply.strip() == last_reply.strip():
            reply = (
                "I've already shared the main details above 😊 "
                "Would you like information about fees, duration, eligibility, or career opportunities?"
            )
        if db:
            log_action(
                db,
                "response_generated",
                reply[:300]
            )
        if not has_local_context:
            try:
                add_external_knowledge(user_message, reply)
            except Exception:
                pass
        add_history(session_id, "assistant", reply)
        store_message(session_id, "assistant", reply)
        save_memory(session_id, user_message, reply)
        return reply

    if not has_local_context:
        fallback_prompt = f"""
You are {ASSISTANT_NAME}, an AI assistant for Technovalley.
Answer the following question accurately using general knowledge if necessary.
Do not invent any company-specific details beyond what is known about Technovalley Software India Private Limited.

USER MESSAGE:
{user_message}

ANSWER:
"""
        reply = ask_ollama(fallback_prompt)
        if reply and len(reply) > 5:
            if db:
                log_action(
                    db,
                    "response_generated",
                    reply[:300]
                )
            try:
                add_external_knowledge(user_message, reply)
            except Exception:
                pass
            add_history(session_id, "assistant", reply)
            store_message(session_id, "assistant", reply)
            save_memory(session_id, user_message, reply)
            return reply

    fallback = """
I'm here with you 😊

I can help with technology learning, courses, AI, cybersecurity, career guidance, or even casual conversation.
"""

    return fallback
