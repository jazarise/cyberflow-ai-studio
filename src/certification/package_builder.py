from .models import ReleaseArchive, EnterpriseCertificate, SDKPackage, DocumentationSuite

class PackageBuilder:
    """Archives the final enterprise payload."""
    
    def build(self, version: str, sdk: SDKPackage, docs: DocumentationSuite, cert: EnterpriseCertificate) -> ReleaseArchive:
        return ReleaseArchive(
            version=version,
            sdk=sdk,
            docs=docs,
            cert=cert
        )
