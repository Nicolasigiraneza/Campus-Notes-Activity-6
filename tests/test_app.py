import app as app_module


def test_add_note_rejects_empty_title(client):
    response = client.post(
        "/add",
        data={"title": "", "content": "Test content"}
    )

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert "Please provide both a title and content." in session["_flashes"][0][1]


def test_add_note_rejects_empty_content(client):
    response = client.post(
        "/add",
        data={"title": "Test title", "content": ""}
    )

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert "Please provide both a title and content." in session["_flashes"][0][1]


def test_add_note_saves_to_database(client, clean_db):
    response = client.post(
        "/add",
        data={"title": "Automated Test", "content": "Testing note creation"}
    )

    assert response.status_code == 302

    with app_module.get_db_connection() as conn:
        note = conn.execute(
            "SELECT * FROM notes WHERE title = %s",
            ("Automated Test",)
        ).fetchone()

    assert note is not None
    assert note["content"] == "Testing note creation"


def test_index_displays_notes(client, clean_db):
    client.post(
        "/add",
        data={"title": "Display Test", "content": "Testing note display"}
    )

    response = client.get("/")

    assert response.status_code == 200
    assert b"Display Test" in response.data
    assert b"Testing note display" in response.data


def test_delete_note(client, clean_db):
    client.post(
        "/add",
        data={"title": "Delete Test", "content": "This note will be deleted"}
    )

    with app_module.get_db_connection() as conn:
        note = conn.execute(
            "SELECT id FROM notes WHERE title = %s",
            ("Delete Test",)
        ).fetchone()

    response = client.post(f"/delete/{note['id']}")

    assert response.status_code == 302

    with app_module.get_db_connection() as conn:
        deleted_note = conn.execute(
            "SELECT * FROM notes WHERE id = %s",
            (note["id"],)
        ).fetchone()

    assert deleted_note is None
