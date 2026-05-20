import httpx
from config import settings


def _local_workforce_insights(stats: dict) -> str:
    total = stats["total_employees"]
    active = stats["active_employees"]
    depts = stats["total_departments"]
    payroll = stats["total_salary"]
    on_leave = stats["on_leave"]
    terminated = stats["terminated"]
    top_dept = stats.get("top_department") or "N/A"

    lines = [
        f"Workforce snapshot: {total} employees across {depts} departments.",
        f"{active} active staff; monthly payroll about ₹{payroll:,.0f}.",
    ]
    if on_leave:
        lines.append(f"{on_leave} employee(s) on leave — plan coverage for {top_dept}.")
    if terminated:
        lines.append(f"{terminated} terminated record(s) — review offboarding and access revocation.")
    if total and active / total < 0.8:
        lines.append("Less than 80% of staff are active; consider status cleanup or hiring.")
    lines.append("Tip: add OPENAI_API_KEY in .env for deeper AI recommendations.")
    return "\n\n".join(lines)


def _local_position_hint(position: str, department: str) -> str:
    dept = department or "General"
    role = position.strip() or "Team Member"
    return (
        f"Suggested scope for {role} ({dept}): own day-to-day deliverables, "
        f"collaborate with {dept} leads, and report progress in weekly standups. "
        f"Define 3 measurable KPIs for this role in the first 30 days."
    )


async def _openai_chat(prompt: str) -> str | None:
    if not settings.OPENAI_API_KEY:
        return None
    async with httpx.AsyncClient(timeout=45.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.OPENAI_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an HR analytics assistant. Be concise, practical, and professional.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "max_tokens": 450,
                "temperature": 0.4,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()


async def generate_workforce_insights(stats: dict) -> dict:
    prompt = f"""Analyze this employee management data and give 4-5 bullet insights for an HR admin:
- Total employees: {stats['total_employees']}
- Active: {stats['active_employees']}
- On leave: {stats['on_leave']}
- Terminated: {stats['terminated']}
- Departments: {stats['total_departments']}
- Monthly payroll (INR): {stats['total_salary']:.0f}
- Average salary (INR): {stats['avg_salary']:.0f}
- Department headcount: {stats.get('dept_breakdown', [])}
Keep under 120 words. Use bullet points."""

    try:
        text = await _openai_chat(prompt)
        if text:
            return {"insights": text, "source": "openai"}
    except Exception:
        pass

    return {"insights": _local_workforce_insights(stats), "source": "local"}


async def suggest_position_description(position: str, department: str) -> dict:
    role = position.strip() or "Employee"
    dept = department.strip() or "General"

    prompt = f"""Write a short job responsibility blurb (3-4 sentences) for:
Role: {role}
Department: {dept}
Tone: professional, suitable for an internal HR system."""

    try:
        text = await _openai_chat(prompt)
        if text:
            return {"suggestion": text, "source": "openai"}
    except Exception:
        pass

    return {"suggestion": _local_position_hint(role, dept), "source": "local"}
