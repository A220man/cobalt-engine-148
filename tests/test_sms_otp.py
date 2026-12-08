"""
Tests for SMS OTP newline support (WebOTP API compliance) and multi-template management.
"""
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

# --- Newline support tests (existing) ---

def test_default_template_has_newline():
    """Default template should contain at least one newline for WebOTP."""
    response = client.get("/api/auth/sms/otp/template")
    assert response.status_code == 200
    data = response.json()
    assert '\n' in data["template"] or '\r\n' in data["template"]

def test_template_accepts_literal_newlines():
    """Template should accept literal newlines in the template string."""
    template_text = "Your code is: {{code}}\n\nPlease verify."
    response = client.post("/api/auth/sms/otp/template", json={"template": template_text})
    assert response.status_code == 200
    data = response.json()
    assert data["template"] == template_text

def test_template_accepts_actual_newlines_from_json():
    """Template should accept newlines (which JSON \\n becomes)."""
    template_text = "Code: {{code}}\n\nExpires in 5 min."
    response = client.post("/api/auth/sms/otp/template", json={"template": template_text})
    assert response.status_code == 200
    data = response.json()
    assert '\n' in data["template"]
    assert data["template"].count('\n') >= 2

def test_template_rejects_no_newline():
    """Template without newline should be rejected (WebOTP requirement)."""
    template_text = "Code: {{code}} No newline here."
    response = client.post("/api/auth/sms/otp/template", json={"template": template_text})
    assert response.status_code == 422  # Validation error

def test_template_requires_code_placeholder():
    """Template must contain {{code}} placeholder."""
    template_text = "No placeholder here\n"
    response = client.post("/api/auth/sms/otp/template", json={"template": template_text})
    assert response.status_code == 422

def test_send_otp_preserves_newlines():
    """Sending OTP should preserve newlines in rendered message."""
    template_text = "Verify: {{code}}\n\nExpires soon."
    client.post("/api/auth/sms/otp/template", json={"template": template_text})
    response = client.post("/api/auth/sms/otp/send", json={"phone": "+15551234567"})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "WebOTP compliant: True" in data["message"]

def test_multiple_newlines_accepted():
    """Multiple newlines should be accepted."""
    template_text = "Code: {{code}}\n\n\n\nExpires soon."
    response = client.post("/api/auth/sms/otp/template", json={"template": template_text})
    assert response.status_code == 200
    data = response.json()
    assert data["template"].count('\n') >= 3


def test_health_endpoint():
    """Health endpoint should return healthy status."""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'

# --- CRLF tests (existing) ---

def test_template_accepts_crlf_newlines():
    """Template should accept CRLF (\\r\\n) newlines for WebOTP compliance."""
    template_text = "Code: {{code}}\r\n\r\nExpires soon."
    response = client.post("/api/auth/sms/otp/template", json={"template": template_text})
    assert response.status_code == 200
    data = response.json()
    assert "\r\n" in data["template"]
    assert data["template"].count("\r\n") >= 1

def test_send_otp_preserves_crlf_newlines():
    """Sending OTP should preserve CRLF newlines in rendered message."""
    template_text = "Verify: {{code}}\r\n\r\nExpires soon."
    client.post("/api/auth/sms/otp/template", json={"template": template_text})
    response = client.post("/api/auth/sms/otp/send", json={"phone": "+15551234567"})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "WebOTP compliant: True" in data["message"]

# --- Multi-template management tests (new) ---

def test_create_named_template():
    """Should create and store a named template."""
    template_text = "Welcome! Your code is: {{code}}\n\nWelcome to our service."
    response = client.post("/api/auth/sms/otp/template", json={"template_id": "welcome", "template": template_text})
    assert response.status_code == 200
    data = response.json()
    assert data["template_id"] == "welcome"
    assert data["template"] == template_text

def test_list_templates():
    """Should list all available templates."""
    # Ensure default exists
    client.get("/api/auth/sms/otp/template")
    # Add a named template
    client.post("/api/auth/sms/otp/template", json={"template_id": "promo", "template": "Promo code: {{code}}\n\nValid until expiry."})
    response = client.get("/api/auth/sms/otp/templates")
    assert response.status_code == 200
    data = response.json()
    assert "default" in data["templates"]
    assert "promo" in data["templates"]

def test_get_named_template():
    """Should retrieve a specific named template."""
    template_text = "Special: {{code}}\n\nFor internal use only."
    client.post("/api/auth/sms/otp/template", json={"template_id": "internal", "template": template_text})
    response = client.get("/api/auth/sms/otp/template?template_id=internal")
    assert response.status_code == 200
    data = response.json()
    assert data["template"] == template_text

def test_send_otp_with_named_template():
    """Should send OTP using a named template."""
    template_text = "Your promo code is: {{code}}\n\nExpires today."
    client.post("/api/auth/sms/otp/template", json={"template_id": "promo", "template": template_text})
    response = client.post("/api/auth/sms/otp/send", json={"phone": "+15551234567", "template_id": "promo"})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "WebOTP compliant: True" in data["message"]

def test_template_validation_per_template():
    """Template validation should apply per template (must have newline and placeholder)."""
    # Template without newline should be rejected
    response = client.post("/api/auth/sms/otp/template", json={"template_id": "bad", "template": "No newline here {{code}}"})
    assert response.status_code == 422

    # Template without placeholder should be rejected
    response = client.post("/api/auth/sms/otp/template", json={"template_id": "bad2", "template": "Just a newline\n"})
    assert response.status_code == 422

def test_backward_compatibility_default_template():
    """All existing functionality should work with default template (no template_id specified)."""
    # Create template without template_id should use "default"
    template_text = "Code: {{code}}\n\nExpires in 5 min."
    response = client.post("/api/auth/sms/otp/template", json={"template": template_text})
    assert response.status_code == 200
    data = response.json()
    assert data["template_id"] == "default"
    assert data["template"] == template_text

    # Get default template without specifying template_id
    response = client.get("/api/auth/sms/otp/template")
    assert response.status_code == 200
    data = response.json()
    assert "\n" in data["template"]

def test_multiple_named_templates_independent():
    """Named templates should be independent of each other (verify via template retrieval)."""
    # Create two named templates
    client.post("/api/auth/sms/otp/template", json={"template_id": "template_a", "template": "Code A: {{code}}\n\nFrom A"})
    client.post("/api/auth/sms/otp/template", json={"template_id": "template_b", "template": "Code B: {{code}}\n\nFrom B"})
    
    # Verify templates are stored independently by retrieving them
    response = client.get("/api/auth/sms/otp/template?template_id=template_a")
    assert response.status_code == 200
    data_a = response.json()
    assert data_a["template"] == "Code A: {{code}}\n\nFrom A"
    
    response = client.get("/api/auth/sms/otp/template?template_id=template_b")
    assert response.status_code == 200
    data_b = response.json()
    assert data_b["template"] == "Code B: {{code}}\n\nFrom B"
    
    # Verify the templates are distinct
    assert data_a["template"] != data_b["template"]
