import pytest
from backend.app.schemas import Brief
from backend.app.engine import mock_content, validate

@pytest.mark.parametrize("topic",["Science","Technology","Nature","Language","Logic","History","General knowledge","Astronomy","Other"])
@pytest.mark.parametrize("fmt",["trivia","word"])
def test_curated_banks(topic,fmt):
    b=Brief(topic=topic,format=fmt)
    assert validate(mock_content(b),b)["passed"]
