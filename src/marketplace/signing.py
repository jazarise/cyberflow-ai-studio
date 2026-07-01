from .models import AutomationPackage

class SigningEngine:
    """Cryptographically signs packages to assert publisher identity."""
    
    def sign(self, package: AutomationPackage) -> bool:
        # Mock cryptographic signing
        package.is_signed = True
        return True
