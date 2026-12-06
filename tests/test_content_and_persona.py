import mico_fantasy5_picker as f5
from src.content_filter import check_safe
from src.persona_manager import PersonaManager


def test_explicit_text_allowed_by_default():
    ok, reason = check_safe("caption for a booty-out thong clip, explicit and proud")
    assert ok, reason


def test_blacklist_term_blocked():
    ok, reason = check_safe("a bdsm scene")
    assert not ok and reason.startswith("blacklist:")


def test_placeholder_moderation_endpoint_is_skipped():
    # nsfw_config.yaml points at moderation.example; it must not be called
    ok, reason = check_safe("hello")
    assert ok and reason == "ok"


def test_persona_loads_and_allows():
    pm = PersonaManager("sensual")
    assert pm.persona["name"] == "sensual"
    assert pm.handle_request("tell me something spicy")["status"] == "ok"


def test_root_shims_import():
    import content_filter, src_content_filter, src_persona_manager  # noqa: F401
    assert content_filter.check_safe is check_safe


def test_fantasy5_tickets_valid():
    picks = f5.get_picks(count=5, strategy="mixed", seed=1)
    assert len(picks) == 5
    for p in picks:
        assert len(p) == 5 and len(set(p)) == 5
        assert list(p) == sorted(p)
        assert all(1 <= n <= 39 for n in p)
    assert f5.get_picks(count=3, seed=9) == f5.get_picks(count=3, seed=9)


def test_fantasy5_playslip_respects_budget():
    slip = f5.give_fantasy5_of_the_day(count=5, budget_level=2, seed=3)
    assert "Tickets: 2" in slip and "Cost: $2" in slip
