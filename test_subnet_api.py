import pytest
from app import app


@pytest.mark.parametrize("prefix, first, last, count", [
    (0, "0.0.0.1", "255.255.255.254", 2**32 - 2),
    (31, "192.0.2.2", "192.0.2.3", 2),
    (32, "192.0.2.3", "192.0.2.3", 1),
])
def test_subnet_boundaries(prefix, first, last, count):
    response = app.test_client().post("/api/subnet_info", json={"ip": "192.0.2.3", "prefix": prefix})
    subnet = response.get_json()["subnet"]
    assert (subnet["first_host"], subnet["last_host"], subnet["usable_hosts"]) == (first, last, count)


@pytest.mark.parametrize("prefix", ["abc", -1, 33, 1.5, True])
def test_invalid_prefix(prefix):
    response = app.test_client().post("/api/subnet_info", json={"ip": "192.0.2.3", "prefix": prefix})
    assert response.status_code == 400
