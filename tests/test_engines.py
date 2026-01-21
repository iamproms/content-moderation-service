import pytest
from app.engines.text_engine import TextEngine
from app.engines.decision_engine import DecisionEngine
from app.schemas import Verdict

def test_text_engine_rules():
    engine = TextEngine()
    # Safe
    assert engine.check_rules("Hello world") == []
    # Scam
    violations = engine.check_rules("dm me on whatsapp 12345")
    assert "scam_keyword_match" in violations

def test_decision_engine_logic():
    engine = DecisionEngine()
    
    # 1. Clean
    v, r = engine.decide([], 0.0, 0.0, "")
    assert v == Verdict.CLEAN
    assert r == []
    
    # 2. Block on Rule
    v, r = engine.decide(["scam_match"], 0.1, 0.0, "")
    assert v == Verdict.BLOCK
    assert r == ["scam_match"]
    
    # 3. Block on High Toxicity
    v, r = engine.decide([], 0.99, 0.0, "")
    assert v == Verdict.BLOCK
    assert "toxic_high_confidence" in r
    
    # 4. Flag on Medium Toxicity
    v, r = engine.decide([], 0.75, 0.0, "")
    assert v == Verdict.FLAG
    assert "toxic_review_needed" in r
