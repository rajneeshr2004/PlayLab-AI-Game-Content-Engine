import pytest
from backend.app.schemas import Brief,Content
from backend.app.engine import mock_content,validate,generate

@pytest.mark.parametrize("fmt",["trivia","word"])
@pytest.mark.parametrize("version",["v1","v2"])
def test_demo_valid(fmt,version):
    b=Brief(topic="Science",format=fmt,prompt_version=version)
    c,v,e,p=generate(b)
    assert v["passed"]
    assert e["score"] is None and p["provider"]=="demo"
    assert p["prompt_version"]==version

def test_duplicate_options():
    b=Brief(topic="Science")
    c=mock_content(b)
    c.questions[0].options=["same"]*4
    assert not validate(c,b)["passed"]

def test_invalid_scramble():
    b=Brief(topic="Nature",format="word")
    c=mock_content(b);c.words[0].scramble="ZZZZ"
    assert any(i["category"]=="INVALID_SCHEMA" for i in validate(c,b)["issues"])

def test_invalid_schema():
    with pytest.raises(ValueError): Content.model_validate({"title":"x"})
