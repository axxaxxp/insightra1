from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_script_renders_without_runtime_exceptions():
    app_path = Path(__file__).resolve().parents[1] / "app" / "main.py"

    app = AppTest.from_file(str(app_path), default_timeout=60)
    # Reproduce a browser session retaining the obsolete slider stop from the
    # previous workspace version; the app must migrate it before widget render.
    app.session_state["intelligence_panel_width"] = 3.2
    app.run()

    assert not app.exception, "\n".join(
        str(exception.message) for exception in app.exception
    )
    assert any("FinOps AI" in str(element.value) for element in app.markdown)
