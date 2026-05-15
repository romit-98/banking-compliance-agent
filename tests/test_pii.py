from src.security.pii_handler import redact


def test_redacts_email():
    out, r = redact("Contact john.smith@example.com for details")
    assert "[REDACTED_EMAIL_1]" in out
    assert r[0].pii_type == "EMAIL"


def test_redacts_valid_pan():
    # 4111 1111 1111 1111 passes Luhn
    out, r = redact("Card 4111 1111 1111 1111 was used")
    assert any(x.pii_type == "PAN" for x in r)
    assert "4111" not in out


def test_does_not_redact_invalid_pan():
    out, r = redact("Random digits 1234 5678 9012 3456 are not a card")
    assert not any(x.pii_type == "PAN" for x in r)


def test_redacts_au_tfn():
    out, r = redact("TFN 123 456 789 on file")
    assert any(x.pii_type == "AU_TFN" for x in r)


def test_preserves_non_pii_text():
    out, _ = redact("PCI DSS Requirement 3 covers stored cardholder data")
    assert out == "PCI DSS Requirement 3 covers stored cardholder data"
