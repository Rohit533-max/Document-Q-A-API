from types import SimpleNamespace

import pytest

from app.models.query import Query
from app.routers import search as search_router
from app.services import llm


class FakeSession:
    def __init__(self, *, fail_commit=False):
        self.added = []
        self.commit_calls = 0
        self.refresh_calls = 0
        self.rollback_calls = 0
        self.close_calls = 0
        self.fail_commit = fail_commit

    def add(self, instance):
        self.added.append(instance)

    def commit(self):
        self.commit_calls += 1
        if self.fail_commit:
            raise RuntimeError("database unavailable")

    def refresh(self, instance):
        self.refresh_calls += 1

    def rollback(self):
        self.rollback_calls += 1

    def close(self):
        self.close_calls += 1


def test_generate_ans_uses_context_and_saves_query(monkeypatch):
    user = SimpleNamespace(id=17)
    chunk = SimpleNamespace(
        document_id=23,
        content="The launch code is ORBIT 42.",
        page_number=4,
        document=SimpleNamespace(title="Launch Plan"),
    )
    db = FakeSession()
    prompts = []

    monkeypatch.setattr(llm, "get_data", lambda query, owner: [chunk])
    monkeypatch.setattr(llm, "SessionLocal", lambda: db)
    monkeypatch.setattr(
        llm,
        "ask_llm",
        lambda prompt: prompts.append(prompt) or "ORBIT 42",
    )

    result = llm.generate_ans("What is the launch code?", user)

    assert result == {
        "answer": "ORBIT 42",
        "sources": [
            {
                "id": 23,
                "title": "Launch Plan",
                "page": 4,
                "text": "The launch code is ORBIT 42.",
            }
        ],
    }
    assert len(prompts) == 1
    assert "The launch code is ORBIT 42." in prompts[0]
    assert "What is the launch code?" in prompts[0]
    assert len(db.added) == 1
    assert isinstance(db.added[0], Query)
    assert db.added[0].user_id == user.id
    assert db.added[0].question == "What is the launch code?"
    assert db.added[0].answer == "ORBIT 42"
    assert (db.commit_calls, db.refresh_calls, db.close_calls) == (1, 1, 1)


def test_generate_ans_returns_fallback_when_no_chunks(monkeypatch):
    user = SimpleNamespace(id=17)
    db = FakeSession()
    llm_called = False

    def unexpected_llm_call(prompt):
        nonlocal llm_called
        llm_called = True
        raise AssertionError("LLM should not be called without retrieved context")

    monkeypatch.setattr(llm, "get_data", lambda query, owner: [])
    monkeypatch.setattr(llm, "SessionLocal", lambda: db)
    monkeypatch.setattr(llm, "ask_llm", unexpected_llm_call)

    result = llm.generate_ans("What is the launch code?", user)

    assert result == {
        "answer": "I don't Know, The provided document don't contain this information.",
        "sources": [],
    }
    assert llm_called is False
    assert len(db.added) == 1
    assert db.added[0].answer == result["answer"]
    assert db.commit_calls == 1
    assert db.refresh_calls == 1
    assert db.close_calls == 1


def test_generate_ans_rolls_back_and_closes_when_save_fails(monkeypatch):
    user = SimpleNamespace(id=17)
    db = FakeSession(fail_commit=True)

    monkeypatch.setattr(llm, "get_data", lambda query, owner: [])
    monkeypatch.setattr(llm, "SessionLocal", lambda: db)

    with pytest.raises(RuntimeError, match="database unavailable"):
        llm.generate_ans("Question", user)

    assert db.commit_calls == 1
    assert db.rollback_calls == 1
    assert db.close_calls == 1


def test_ask_llm_calls_gemini_with_expected_model(monkeypatch):
    generated = SimpleNamespace(text="Answer from Gemini")
    calls = []

    def generate_content(*, model, contents):
        calls.append((model, contents))
        return generated

    fake_client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate_content)
    )
    monkeypatch.setattr(llm, "client", fake_client)

    answer = llm.ask_llm("Test prompt")

    assert answer == "Answer from Gemini"
    assert calls == [("gemini-3.5-flash-lite", "Test prompt")]


def test_search_route_returns_generated_answer(
    authenticated_client, test_user, monkeypatch
):
    generated = {
        "answer": "ORBIT 42",
        "sources": [{"id": 23, "title": "Launch Plan", "page": 4}],
    }
    calls = []

    def fake_generate_ans(query, user):
        calls.append((query, user.id))
        return generated

    monkeypatch.setattr(search_router, "generate_ans", fake_generate_ans)

    response = authenticated_client.get(
        "/search/",
        params={"query": "What is the launch code?"},
    )

    assert response.status_code == 200
    assert response.json() == generated
    assert calls == [("What is the launch code?", test_user.id)]
