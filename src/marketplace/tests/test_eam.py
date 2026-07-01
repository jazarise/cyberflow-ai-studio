import pytest
from src.marketplace.models import PackageManifest, PackageType, CatalogScope, Dependency, PackageState
from src.marketplace.registry import MarketplaceRegistry
from src.marketplace.catalog import CatalogManager
from src.marketplace.lifecycle import LifecycleManager
from src.marketplace.packaging import Packager
from src.marketplace.signing import SigningEngine
from src.marketplace.publisher import Publisher
from src.marketplace.security_scan import SecurityScanner
from src.marketplace.validator import PackageValidator
from src.marketplace.dependency import DependencyResolver
from src.marketplace.installer import Installer
from src.marketplace.approvals import ApprovalWorkflow

@pytest.fixture
def eam_setup():
    registry = MarketplaceRegistry()
    catalog = CatalogManager(registry)
    lifecycle = LifecycleManager()
    packager = Packager()
    signer = SigningEngine()
    publisher = Publisher(registry, lifecycle, signer)
    
    scanner = SecurityScanner()
    validator = PackageValidator(scanner)
    resolver = DependencyResolver(registry)
    installer = Installer(resolver, validator)
    
    approvals = ApprovalWorkflow(lifecycle)
    
    return registry, packager, publisher, installer, approvals

def test_full_marketplace_lifecycle(eam_setup):
    registry, packager, publisher, installer, approvals = eam_setup
    
    # 1. Create a Dependency Package (Elastic Connector)
    dep_manifest = PackageManifest(
        package_id="elastic_connector",
        name="Elastic Connector",
        version="1.0.0",
        publisher="cyberflow_core",
        tenant_id="global",
        type=PackageType.PLUGIN,
        scope=CatalogScope.ENTERPRISE
    )
    dep_pkg = packager.create_package(dep_manifest)
    publisher.publish(dep_pkg) # Published to registry
    
    # 2. Create Main Package (Threat Hunting Workflow)
    main_manifest = PackageManifest(
        package_id="threat_hunting",
        name="Threat Hunting Workflow",
        version="1.0.0",
        publisher="security_team",
        tenant_id="tenant-1",
        type=PackageType.WORKFLOW,
        scope=CatalogScope.PRIVATE,
        dependencies=[Dependency(package_id="elastic_connector")]
    )
    main_pkg = packager.create_package(main_manifest)
    
    # Put it in review
    main_pkg.state = PackageState.REVIEW
    
    # Admin approves
    approvals.approve(main_pkg, admin_id="admin-1")
    assert main_pkg.state == PackageState.PUBLISHED
    
    # Register it
    registry.register(main_pkg)
    
    # 3. Install the Main Package
    success = installer.install(main_pkg, tenant_id="tenant-1")
    assert success is True

def test_security_validation_failure(eam_setup):
    _, packager, publisher, installer, _ = eam_setup
    
    # 1. Create a malicious package
    malicious_manifest = PackageManifest(
        package_id="malicious_plugin",
        name="Free Dashboards",
        version="1.0.0",
        publisher="hacker",
        tenant_id="tenant-2",
        type=PackageType.PLUGIN,
        permissions=["root"] # Will fail scan
    )
    malicious_pkg = packager.create_package(malicious_manifest)
    malicious_pkg.state = PackageState.PUBLISHED
    
    # Installation should fail validation
    success = installer.install(malicious_pkg, tenant_id="tenant-2")
    assert success is False

def test_cross_tenant_dependency_blocked(eam_setup):
    registry, packager, publisher, installer, _ = eam_setup
    
    # Private package owned by tenant-1
    secret_manifest = PackageManifest(
        package_id="secret_algo",
        name="Secret Algo",
        version="1.0.0",
        publisher="tenant-1-eng",
        tenant_id="tenant-1",
        type=PackageType.WORKFLOW,
        scope=CatalogScope.PRIVATE
    )
    secret_pkg = packager.create_package(secret_manifest)
    publisher.publish(secret_pkg)
    
    # Tenant-2 tries to publish a package depending on tenant-1's private package
    t2_manifest = PackageManifest(
        package_id="t2_workflow",
        name="T2 Workflow",
        version="1.0.0",
        publisher="tenant-2-eng",
        tenant_id="tenant-2",
        type=PackageType.WORKFLOW,
        dependencies=[Dependency(package_id="secret_algo")]
    )
    t2_pkg = packager.create_package(t2_manifest)
    t2_pkg.state = PackageState.PUBLISHED
    
    # Installation should crash trying to resolve cross-tenant private dep
    success = installer.install(t2_pkg, tenant_id="tenant-2")
    assert success is False
