from __future__ import annotations

from app.pipeline.analyzer import DocumentAnalyzer


def test_analyze_text_only_returns_expected_keys():
    analyzer = DocumentAnalyzer()
    text = "Name: John Doe\nDOB: 1990-01-01\nThis is a sample document."
    result = analyzer.analyze_text_only(text)
    data = result.to_dict()
    assert isinstance(data["score"], int)
    assert data["risk_label"] in {"Safe", "Suspicious", "High Risk"}
    assert "nlp" in data and "image" in data and "cross_verify" in data 