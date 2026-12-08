import pytest
from streamlit.testing.v1 import AppTest


def test_app_starts_without_loading_a_session():
    app = AppTest.from_file("app.py", default_timeout=30)
    app.run()

    assert not app.exception
    assert len(app.title) == 1
    assert app.title[0].value == "🏁 F1 Race Data Portfolio"
    assert "Choose a session" in app.info[0].value
