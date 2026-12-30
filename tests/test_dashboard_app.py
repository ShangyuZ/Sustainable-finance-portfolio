"""
Tests that drive the dashboard itself, for behaviour that lives in widget state.

Only the two sections that need no network are exercised; CI's dashboard-smoke
job covers the OWID-backed ones.
"""

from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = Path(__file__).resolve().parent.parent / "project3-climate-dashboard" / "app.py"


def _open(section_word: str) -> AppTest:
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    radio = at.sidebar.radio[0]
    radio.set_value(next(o for o in radio.options if section_word in o)).run()
    assert not at.exception
    return at


def _weights(at: AppTest) -> list[float]:
    return [w.value for w in at.number_input if w.label == "weight"]


@pytest.mark.parametrize("n", [1, 3, 5, 14])
def test_default_weights_total_100_after_changing_holding_count(n):
    """Keyed widgets kept their old values, so four holdings to five gave 120%."""
    at = _open("Calculator")
    assert sum(_weights(at)) == pytest.approx(100.0)
    at.number_input[0].set_value(n).run()
    assert not at.exception
    assert len(_weights(at)) == n
    assert sum(_weights(at)) == pytest.approx(100.0)


def test_edited_weight_survives_other_edits():
    at = _open("Calculator")
    at.number_input[1].set_value(40.0).run()
    at.text_input[0].set_value("Holding A").run()
    assert _weights(at)[0] == pytest.approx(40.0)


def test_carbon_price_metrics_state_the_date_of_the_data():
    """The bundled series is static; an undated price would read as today's."""
    at = _open("EU Carbon Price")
    labels = [m.label for m in at.metric]
    assert any(l.startswith("Last price in series (") for l in labels)
    assert not any(l == "Latest Price" for l in labels)
