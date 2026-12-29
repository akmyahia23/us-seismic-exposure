import pandas as pd
import pytest

from exposure.core import assign, by_state, state_from_place


@pytest.mark.parametrize("place,expected", [
    ("12 km SW of Ferndale, CA", "CA"),
    ("Northern California", "CA"),
    ("offshore Oregon", "OR"),
    ("Central Alaska", "AK"),
    ("38 km S of Trona, California", "CA"),
    ("West Virginia", "WV"),
    ("Virginia", "VA"),
    ("New Mexico", "NM"),
    ("Hawaii region, Hawaii", "HI"),
    ("Baja California, Mexico", None),
    ("Gulf of California", None),
    ("Vancouver Island, Canada region", None),
    ("Sonora, Mexico", None),
    ("", None),
    (None, None),
])
def test_state_from_place(place, expected):
    assert state_from_place(place) == expected


def test_by_state_counts_and_dedup():
    df = pd.DataFrame({
        "id": ["a", "a", "b", "c", "d"],
        "time": ["2019-07-06T03:19:53.040Z"] * 2 + ["2018-11-30T17:29:29.330Z", "2011-08-23T17:51:04.000Z", "2010-04-04T22:40:42.000Z"],
        "mag": [7.1, 7.1, 7.1, 5.8, 7.2],
        "place": ["Ridgecrest, CA", "Ridgecrest, CA", "Southern Alaska", "Virginia", "Baja California, Mexico"],
    })
    t = by_state(assign(df)).set_index("state")
    assert t.loc["CA", "events"] == 1 and t.loc["AK", "events"] == 1 and t.loc["VA", "largest_magnitude"] == 5.8
    assert "MX" not in t.index and len(t) == 3
