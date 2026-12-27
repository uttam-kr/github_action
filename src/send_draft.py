import datetime
import os
import smtplib
from email.message import EmailMessage
from google import genai

TOPICS = [
    # Kubernetes
    "Pod Disruption Budgets (PDB) in production clusters",
    "Liveness vs Readiness vs Startup probes mistakes",
    "Kubernetes QoS classes: Guaranteed vs Burstable vs BestEffort",
    "Requests vs Limits and why CPU throttling happens",
    "Services, Ingress vs Gateway API in Kubernetes",
    "Autoscaling: HPA vs KEDA vs Karpenter",
    "Graceful shutdown with preStop hooks and terminationGracePeriodSeconds",
    "Helm rollback pitfalls and atomic upgrades",
    "Debugging CrashLoopBackOff faster with kubectl debug",
    "Taints, Tolerations vs Node Affinity",
    "Topology Spread Constraints for multi-AZ resilience",
    # Platform Engineering & GitOps
    "Argo CD sync waves and resource hooks",
    "FinOps: right-sizing Kubernetes workloads to cut cloud bills",
    # Observability & DevSecOps
    "Prometheus alerting without alert fatigue",
    "SLIs, SLOs, and Error Budgets explained simply",
    "Policy as Code with OPA / Kyverno",
    "Pod Security Standards (Restricted vs Baseline)",
    "Read-only root filesystems and least-privilege SecurityContext",
    # AI for DevOps
    "Running local LLMs on Kubernetes: resource & GPU scheduling basics",
    "Using MCP & AI Agents safely in DevOps workflows",
]


def generate_draft():
    day_index = datetime.datetime.now(datetime.timezone.utc).timetuple().tm_yday
    topic = TOPICS[day_index % len(TOPICS)]

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = f"""
You are a Senior Cloud Ops & DevOps Engineer sharing daily practical insights on X.
Write ONE sharp, high-signal post about: "{topic}".

Rules:
- Strictly under 270 characters so it fits in a single X post.
- No cringe openers ("Hey folks!", "Did you know?", "Let's dive in"). Start straight with the insight.
- Include one concrete gotcha, rule of thumb, or short kubectl/YAML snippet if it fits cleanly.
- Use at most 2 relevant hashtags (#Kubernetes #DevOps).
- Output ONLY the post text itself, nothing else.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return topic, response.text.strip()


def send_gmail(topic: str, draft: str) -> None:
    gmail_address = os.environ["GMAIL_ADDRESS"]
    app_password = os.environ["GMAIL_APP_PASSWORD"].replace(" ", "")

    msg = EmailMessage()
    msg["Subject"] = f"📌 Daily K8s X Draft ({len(draft)}/280 chars): {topic}"
    msg["From"] = gmail_address
    msg["To"] = gmail_address
    msg.set_content(draft)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(gmail_address, app_password)
        smtp.send_message(msg)


if __name__ == "__main__":
    topic, draft = generate_draft()
    print(f"Topic: {topic}\nDraft ({len(draft)} chars):\n{draft}\n")
    send_gmail(topic, draft)
    print("Sent to Gmail successfully.")
