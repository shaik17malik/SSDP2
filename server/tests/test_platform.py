import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
async def client():
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
            yield ac


@pytest.mark.asyncio
async def test_health_check_and_ssdp_branding(client: AsyncClient):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["status"] == "healthy"
    assert body["data"]["platform"] == "SSDP"


@pytest.mark.asyncio
async def test_auth_login_and_faculty_policy(client: AsyncClient):
    resp = await client.post(
        "/api/auth/login",
        json={"email": "student@college.edu", "password": "Password123!"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["user"]["role"] == "student"
    token = data["access_token"]

    me_resp = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["data"]["user"]["email"] == "student@college.edu"

    fac_resp = await client.post(
        "/api/auth/login",
        json={"email": "faculty@ssp.edu", "password": "FacultyPass123!"},
    )
    assert fac_resp.status_code == 403
    assert fac_resp.json()["error"]["code"] == "FACULTY_SIGNIN_DISABLED"


@pytest.mark.asyncio
async def test_rbac_blocks_student_from_admin(client: AsyncClient):
    login = await client.post(
        "/api/auth/login",
        json={"email": "student@college.edu", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}
    resp = await client.get("/api/admin/analytics", headers=headers)
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_three_sections_reference_module_practice_and_homework(client: AsyncClient):
    secs = await client.get("/api/modules/sections")
    assert secs.status_code == 200
    section_names = [s["name"] for s in secs.json()["data"]["sections"]]
    assert section_names == ["Quantitative Aptitude", "Logical Reasoning", "Verbal Ability"]

    mods = await client.get("/api/modules", params={"section": "Quantitative Aptitude"})
    assert mods.status_code == 200
    qa_mods = mods.json()["data"]["modules"]
    assert len(qa_mods) == 19

    lr_mods = await client.get("/api/modules", params={"section": "Logical Reasoning"})
    assert len(lr_mods.json()["data"]["modules"]) == 14

    va_mods = await client.get("/api/modules", params={"section": "Verbal Ability"})
    assert len(va_mods.json()["data"]["modules"]) == 9

    qa_mod_id = qa_mods[0]["id"]

    login = await client.post(
        "/api/auth/login",
        json={"email": "student@college.edu", "password": "Password123!"},
    )
    s_headers = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}

    # Student module detail sanitizes practice answers
    detail = await client.get(f"/api/modules/{qa_mod_id}", headers=s_headers)
    assert detail.status_code == 200
    mod_data = detail.json()["data"]["module"]
    assert len(mod_data["concepts"]) >= 3
    assert len(mod_data["solved_examples"]) >= 5
    assert len(mod_data["practice_questions"]) >= 10
    for pq in mod_data["practice_questions"]:
        assert "correct_index" not in pq

    # Update concept study progress
    prog = await client.post(
        f"/api/modules/{qa_mod_id}/progress",
        json={
            "completed_concepts": [c["id"] for c in mod_data["concepts"]],
            "viewed_intro": True,
            "viewed_formulas": True,
            "viewed_examples": True,
        },
        headers=s_headers,
    )
    assert prog.status_code == 200
    assert prog.json()["data"]["progress"]["completion_percent"] >= 65.0

    # Submit interactive practice MCQs (separate from assessments)
    answers = {pq["id"]: 1 for pq in mod_data["practice_questions"]}
    prac = await client.post(
        f"/api/modules/{qa_mod_id}/practice",
        json={"answers": answers},
        headers=s_headers,
    )
    assert prac.status_code == 200
    assert prac.json()["data"]["attempt"]["accuracy_percent"] > 0

    # Submit module homework
    hw_id = mod_data["homework"][0]["id"]
    hw_sub = await client.post(
        f"/api/homework/{hw_id}/submit",
        data={
            "written_response": "I checked divisibility by 3 and 4 first, then subtracted the remainder from 9999.",
            "objective_answers_json": '{"hw-q1": 1, "hw-q2": 2, "hw-q3": 1}',
        },
        headers=s_headers,
    )
    assert hw_sub.status_code == 201
    assert hw_sub.json()["data"]["submission"]["auto_score"] == 15.0


@pytest.mark.asyncio
async def test_independent_assessments_question_bank_and_pdf_report(client: AsyncClient):
    s_login = await client.post(
        "/api/auth/login",
        json={"email": "student@college.edu", "password": "Password123!"},
    )
    s_headers = {"Authorization": f"Bearer {s_login.json()['data']['access_token']}"}

    a_login = await client.post(
        "/api/auth/login",
        json={"email": "admin@ssp.edu", "password": "AdminPass123!"},
    )
    a_headers = {"Authorization": f"Bearer {a_login.json()['data']['access_token']}"}

    # Question bank has 100+ questions per section
    qb = await client.get("/api/assessments/question-bank", headers=a_headers)
    assert qb.status_code == 200
    counts = qb.json()["data"]["counts"]
    assert counts["Quantitative Aptitude"] >= 100
    assert counts["Logical Reasoning"] >= 100
    assert counts["Verbal Ability"] >= 100

    # 4 Assessment categories
    alist = await client.get("/api/assessments", headers=s_headers)
    assert alist.status_code == 200
    categories = [a["category"] for a in alist.json()["data"]["assessments"]]
    assert categories == ["Quantitative Aptitude", "Logical Reasoning", "Verbal Ability", "Combined"]

    combined = next(a for a in alist.json()["data"]["assessments"] if a["category"] == "Combined")
    start = await client.post(f"/api/assessments/{combined['id']}/start", headers=s_headers)
    assert start.status_code == 200
    questions = start.json()["data"]["questions"]
    assert len(questions) == 30
    for q in questions:
        assert "correct_index" not in q

    # Refresh / resume returns exact same question set
    resume = await client.post(f"/api/assessments/{combined['id']}/start", headers=s_headers)
    assert resume.status_code == 200
    assert resume.json()["data"]["resumed"] is True
    assert [q["id"] for q in resume.json()["data"]["questions"]] == [q["id"] for q in questions]

    answers = {q["id"]: 0 for q in questions[:20]}  # leave 10 unanswered
    sub = await client.post(
        f"/api/assessments/{combined['id']}/submit",
        json={
            "attempt_token": start.json()["data"]["attempt_token"],
            "question_ids": [q["id"] for q in questions],
            "answers": answers,
            "time_taken_seconds": 320,
            "auto_submitted": False,
        },
        headers=s_headers,
    )
    assert sub.status_code == 201
    attempt = sub.json()["data"]["attempt"]
    assert attempt["total_questions"] == 30
    assert attempt["attempted_count"] == 20
    assert attempt["unanswered_count"] == 10

    # Progress & PDF reflect real attempt
    prog = await client.get("/api/progress/me", headers=s_headers)
    assert prog.status_code == 200
    assert prog.json()["data"]["metrics"]["assessments_taken"] >= 1

    pdf_resp = await client.get("/api/progress/report.pdf", headers=s_headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")


@pytest.mark.asyncio
async def test_institute_search_and_student_registration_flow(client: AsyncClient):
    pes_resp = await client.get("/api/institutes", params={"q": "PES"})
    assert pes_resp.status_code == 200
    pes_itm = next(i for i in pes_resp.json()["data"]["institutes"] if "Shivamogga" in i["name"])

    reg = await client.post(
        "/api/auth/register",
        json={
            "full_name": "Sanjana",
            "usn": "4PM22CS099",
            "semester": 5,
            "branch": "Computer Science and Engineering (CSE)",
            "email": "sanjana123@example.edu",
            "institute_id": pes_itm["id"],
            "institute_name": pes_itm["name"],
            "password": "SanjanaPass123!",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["data"]["user"]["institute_name"] == "PES Institute of Technology and Management, Shivamogga"

    login = await client.post(
        "/api/auth/login",
        json={"email": "sanjana123@example.edu", "password": "SanjanaPass123!"},
    )
    assert login.status_code == 200
    assert login.json()["data"]["user"]["usn"] == "4PM22CS099"


@pytest.mark.asyncio
async def test_ai_skills_lab_profile_settings_and_export(client: AsyncClient):
    login = await client.post(
        "/api/auth/login",
        json={"email": "student@college.edu", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}

    # AI Skills Lab roadmap, 20-question adaptive practice, submit, mistakes & chat
    roadmap = await client.get("/api/ai-lab/roadmap", headers=headers)
    assert roadmap.status_code == 200
    assert len(roadmap.json()["data"]["milestones"]) >= 1

    gen = await client.post(
        "/api/ai-lab/practice/generate",
        json={"section": "Quantitative Aptitude", "difficulty": "Easy", "count": 20},
        headers=headers,
    )
    assert gen.status_code == 200
    gen_data = gen.json()["data"]
    assert len(gen_data["questions"]) == 20

    submit = await client.post(
        "/api/ai-lab/practice/submit",
        json={
            "session_id": gen_data["session_id"],
            "section": "Quantitative Aptitude",
            "topic": None,
            "difficulty": gen_data["adaptive_difficulty"],
            "questions": gen_data["questions"],
            "answers": {gen_data["questions"][0]["id"]: 0},
            "time_taken_seconds": 45,
        },
        headers=headers,
    )
    assert submit.status_code == 201
    assert submit.json()["data"]["total_questions"] == 20

    mistakes = await client.get("/api/ai-lab/mistakes", headers=headers)
    assert mistakes.status_code == 200

    daily = await client.get("/api/ai-lab/daily-challenge", headers=headers)
    assert daily.status_code == 200
    assert len(daily.json()["data"]["questions"]) == 5

    chat = await client.post(
        "/api/ai-lab/chat",
        json={"message": "Explain Percentages"},
        headers=headers,
    )
    assert chat.status_code == 200
    assert "Percentages" in chat.json()["data"]["reply"]

    # Profile update
    prof = await client.patch(
        "/api/auth/profile",
        json={"phone": "+91 9876543210", "course": "B.E. CSE"},
        headers=headers,
    )
    assert prof.status_code == 200
    assert prof.json()["data"]["user"]["phone"] == "+91 9876543210"

    # Notification preferences, sessions, and CSV export
    pref_put = await client.put(
        "/api/auth/preferences",
        json={
            "weekly_assessment_reminders": False,
            "class_module_alerts": True,
            "streak_progress_notifications": True,
        },
        headers=headers,
    )
    assert pref_put.status_code == 200
    assert pref_put.json()["data"]["preferences"]["weekly_assessment_reminders"] is False

    sessions = await client.get("/api/auth/sessions", headers=headers)
    assert sessions.status_code == 200
    assert len(sessions.json()["data"]["sessions"]) >= 1

    export_csv = await client.get("/api/progress/export.csv", headers=headers)
    assert export_csv.status_code == 200
    assert "text/csv" in export_csv.headers["content-type"]
