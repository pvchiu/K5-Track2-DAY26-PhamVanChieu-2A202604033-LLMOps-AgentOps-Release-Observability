from lab.canary import StickyRouter


def test_assignment_stays_sticky_when_percent_changes():
    router = StickyRouter(salt="test")
    router.set_percent(100)
    assert router.assign("session-1") == "canary"
    router.set_percent(0)
    assert router.assign("session-1") == "canary"
    assert router.assign("session-2") == "stable"


def test_abort_returns_canary_sessions_and_routes_new_sessions_stable():
    router = StickyRouter(salt="test")
    router.set_percent(100)
    router.assign("session-1")
    assert router.abort() == ["session-1"]
    assert router.assign("session-2") == "stable"
