from backend.app.engine import OpenAIProvider
from backend.app.schemas import Brief, Judgment
from backend.app.engine import mock_content
from backend.app.prompts import WEIGHTS

def test_judge_weighted_score_without_network():
    values={k:80 for k in WEIGHTS}
    judgment=Judgment(scores=values,explanations={k:"Example explanation" for k in WEIGHTS},
                      issues=[],categories=[],corrections=[],recommendation="APPROVE_FOR_HUMAN_REVIEW")
    p=OpenAIProvider.__new__(OpenAIProvider)
    p.eval_model="test-model"
    p.parse=lambda *args:(judgment,{"input_tokens":20,"output_tokens":10})
    b=Brief(topic="Science")
    result=p.judge(mock_content(b),b)
    assert result["score"]==80
    assert result["scores"]["clarity"]==80
    assert result["model"]=="test-model"
