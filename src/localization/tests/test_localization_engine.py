import pytest
from src.localization.manager import LocalizationManager
from src.localization.glossary import GlossaryEnforcer

def test_glossary_enforcement():
    enforcer = GlossaryEnforcer()
    original = "The DHCP server assigns an IP Address."
    localized = "El servidor DHCP asigna una IP Address."
    # Both terms DHCP and IP Address should be protected
    assert enforcer.validate_text(original, localized, "es-ES") is True

def test_end_to_end_localization():
    manager = LocalizationManager()
    script = {
        "title": "What is DHCP?",
        "hook": "Ever wondered how you get an IP Address?",
        "body": ["DHCP automates network configuration.", "It avoids manual IP conflicts."],
        "cta": "Subscribe for more networking tips!",
        "keywords": ["DHCP", "Networking", "IP Address"]
    }
    
    # Request a subset of languages to speed up test
    results = manager.localize(script, requested_languages=["es-ES", "hi-IN"])
    
    assert "es-ES" in results
    assert "hi-IN" in results
    
    es_script = results["es-ES"]
    assert "DHCP" in es_script["title"] # Assuming it's protected
    assert "[es-ES]" in es_script["hook"] # Our mock appends this
    
    # Check cache hit on second run
    results2 = manager.localize(script, requested_languages=["es-ES"])
    assert results2["es-ES"] == es_script
