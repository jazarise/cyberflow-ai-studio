from typing import List
from src.research.models import RawSourceData
from .base import BaseProvider

class MockCVEProvider(BaseProvider):
    def collect(self) -> List[RawSourceData]:
        return [
            RawSourceData(
                source_name="NVD",
                content="CVE-2026-XYZ Critical Vulnerability in modern authentication libraries involving Passkeys.",
                url="https://nvd.nist.gov/"
            )
        ]

class MockGitHubProvider(BaseProvider):
    def collect(self) -> List[RawSourceData]:
        return [
            RawSourceData(
                source_name="GitHub Releases",
                content="New FIDO2 library released supporting passwordless flows natively.",
                url="https://github.com/example/fido2"
            )
        ]
