import asyncio
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent


# ─── Sample Data ─────────────────────────────────────────────────────────────

def create_sample_data():
    resume1 = """Faraz
Phone: 8299677254 | Email: rfaraz5678@gmail.com

EDUCATION
B.Tech Computer Science — Chandigarh University (2025)
CGPA: 7.10

EXPERIENCE
Full Stack Intern — Zylu Business Solutions
- Improved booking efficiency by 30%
- Reduced backend latency by 15%
- Increased user retention by 20%

SKILLS
Python, JavaScript, React, Node.js, MongoDB, Express.js, Git, REST APIs

PROJECTS
Connectify — WebRTC video calling app using Agora SDK
Magma — Web3 real estate platform with GSAP animations
LLM File Assistant — File Q&A using Groq LLaMA 3.3-70B
"""

    resume2 = """Asad
Phone: 9875637859 | Email: asad@gmail.com

EDUCATION
B.Tech Computer Science — Chandigarh University (2025)

EXPERIENCE
Backend Developer Intern — TechStartup
- Built REST APIs using Django and PostgreSQL
- Implemented authentication with JWT tokens
- Optimized database queries by 25%

SKILLS
Python, Django, PostgreSQL, REST APIs, Git, Docker, Linux

PROJECTS
Blog Platform — Full stack Django + React app
Chat App — Real-time messaging using WebSockets
"""

    resume3 = """Faiz
Phone: 9665347855 | Email: faiz123@gmail.com

EDUCATION
B.Tech Computer Science — Chandigarh University (2025)

EXPERIENCE
Frontend Developer Intern — DesignCo
- Built responsive UI components in React
- Integrated REST APIs with Axios
- Improved page load speed by 40%

SKILLS
JavaScript, React, HTML, CSS, Tailwind CSS, Git, Figma, REST APIs

PROJECTS
Portfolio Website — Personal portfolio with animations
E-commerce UI — React-based shopping frontend
"""

    resume4 = """Zeeshan
Phone: 4789209754 | Email: zeeshan123@gmail.com

EDUCATION
B.Tech Computer Science — Chandigarh University (2025)

EXPERIENCE
DevOps Intern — CloudSystems
- Managed CI/CD pipelines using GitHub Actions
- Deployed apps on AWS EC2 and S3
- Containerized applications using Docker and Kubernetes

SKILLS
AWS, Docker, Kubernetes, GitHub Actions, Linux, Python, Bash, Terraform

PROJECTS
Auto Deploy Pipeline — CI/CD using GitHub Actions + AWS
Cloud Monitor — AWS resource monitoring dashboard
"""

    resume5 = """Asif
Phone: 9876543210 | Email: asif@gmail.com

EDUCATION
B.Tech Computer Science — Chandigarh University (2025)

EXPERIENCE
AI/ML Intern — DataLabs
- Built ML models using scikit-learn and TensorFlow
- Created LLM-based chatbot using LangChain and Groq
- Developed RAG pipeline with ChromaDB and embeddings

SKILLS
Python, LangChain, TensorFlow, scikit-learn, ChromaDB, Groq, FastAPI, Git

PROJECTS
RAG Chatbot — PDF question answering using LangChain + Groq
Resume Classifier — ML model for resume screening
"""

    jd = """Job Title: Full Stack Developer (AI/ML Focus)

Company: NexTech Solutions

We are looking for a talented Full Stack Developer with:

REQUIRED SKILLS
- Python backend development (Django / FastAPI / Node.js)
- React frontend development
- REST API design and integration
- Database management (PostgreSQL / MongoDB)
- Git version control

GOOD TO HAVE
- LLM / AI integration (LangChain, Groq, OpenAI)
- Cloud deployment (AWS / GCP)
- Docker and containerization
- WebRTC or real-time communication experience

REQUIREMENTS
- B.Tech in Computer Science
- 1+ years experience (internship counts)
- Strong problem-solving skills
- Good communication skills

WHAT WE OFFER
- Competitive salary
- Remote-friendly
- AI-first product team
"""

    (BASE_DIR / "resumes" / "faraz.txt").write_text(resume1)
    (BASE_DIR / "resumes" / "asad.txt").write_text(resume2)
    (BASE_DIR / "resumes" / "faiz.txt").write_text(resume3)
    (BASE_DIR / "resumes" / "zeeshan.txt").write_text(resume4)
    (BASE_DIR / "resumes" / "asif.txt").write_text(resume5)
    (BASE_DIR / "job_desc" / "jd.txt").write_text(jd)

    print("[SETUP] 5 resumes created: faraz, asad, faiz, zeeshan, asif")
    print("[SETUP] Job description created in job_desc/jd.txt")


# ─── Test Scenarios ───────────────────────────────────────────────────────────

async def run_tests():
    from mcp_client import MCPClient
    client = MCPClient()

    print("\n" + "="*50)
    print("  MCP SERVER TEST SUITE")
    print("="*50)

    tests = [
        ("discover",             "discover",             {}),
        ("list_resumes",         "list_resumes",         {}),
        ("read_resume (faraz)",  "read_resume",          {"filename": "faraz.txt"}),
        ("read_resume (asif)",   "read_resume",          {"filename": "asif.txt"}),
        ("read_job_description", "read_job_description", {"filename": "jd.txt"}),
        ("batch_process",        "batch_process",        {"filenames": ["faraz.txt", "asad.txt", "faiz.txt", "zeeshan.txt", "asif.txt"]}),
        ("get_file_hash",        "get_file_hash",        {"filename": "faraz.txt"}),
        ("watch_directory",      "watch_directory",      {}),
        ("list_watched_events",  "list_watched_events",  {}),
    ]

    passed = 0
    failed = 0

    for name, method, params in tests:
        try:
            result = await client.call(method, params)
            print(f"\n[PASS] {name}")
            preview = json.dumps(result)[:120]
            print(f"       {preview}...")
            passed += 1
        except Exception as e:
            print(f"\n[FAIL] {name} — {e}")
            failed += 1

    print(f"\n{'='*50}")
    print(f"  Results: {passed} passed, {failed} failed")
    print("="*50)


# ─── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("[STEP 1] Creating sample data...")
    create_sample_data()

    print("\n[STEP 2] Make sure MCP server is running!")
    print("         Open another terminal and run:")
    print("         python3 filesystem_mcp_server.py\n")

    input("Press ENTER when server is running...")

    print("[STEP 3] Running test scenarios...")
    asyncio.run(run_tests())