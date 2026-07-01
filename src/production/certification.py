import hashlib
from typing import Optional
from .models import ReleaseCertificate

class CertificationAuthority:
    """Mints cryptographic ReleaseCertificates."""
    
    def mint(self, version: str, build_id: str, security_status: str, performance_score: float) -> ReleaseCertificate:
        cert = ReleaseCertificate(
            version=version,
            build_id=build_id,
            commit_hash="abc123mock",
            security_status=security_status,
            performance_score=performance_score,
            is_production_ready=True
        )
        
        # Mock cryptographic signature
        raw = f"{cert.certificate_id}-{version}-{build_id}-{security_status}"
        cert.signature = hashlib.sha256(raw.encode()).hexdigest()
        
        return cert
