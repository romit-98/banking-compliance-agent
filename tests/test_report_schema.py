from src.models.state import ComplianceReport, Finding, PolicyCitation


def test_report_round_trips():
    r = ComplianceReport(
        question="q",
        overall_severity="medium",
        summary="s",
        findings=[
            Finding(
                title="t",
                severity="medium",
                obligation="o",
                observation="ob",
                gap="g",
                recommendation="r",
                citations=[
                    PolicyCitation(
                        standard="PCI DSS v4.0",
                        clause="Req 3.5.1",
                        excerpt="PAN must be rendered unreadable...",
                        source_file="pci_dss_v4.md",
                    )
                ],
            )
        ],
        confidence=0.8,
    )
    dumped = r.model_dump_json()
    assert ComplianceReport.model_validate_json(dumped) == r


def test_confidence_bounds():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        ComplianceReport(question="q", overall_severity="low", summary="",
                         findings=[], confidence=1.5)
