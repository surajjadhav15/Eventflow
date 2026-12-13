from app.models.event import Event


def test_event_has_required_columns():
    expected_columns = {
        "id",
        "event_code",
        "name",
        "venue",
        "category",
        "start_at",
        "ticket_price",
        "seats_available",
    }

    assert expected_columns.issubset(set(Event.__table__.columns.keys()))


def test_event_code_is_unique():
    event_code = Event.__table__.columns["event_code"]

    assert event_code.unique is True


def test_event_has_seat_and_price_constraints():
    constraints = [
        str(constraint.sqltext)
        for constraint in Event.__table__.constraints
        if hasattr(constraint, "sqltext")
    ]

    assert any("seats_available" in item for item in constraints)
    assert any("ticket_price" in item for item in constraints)
