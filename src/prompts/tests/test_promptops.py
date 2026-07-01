import pytest
import os
import shutil
from src.prompts.manager import PromptOpsManager
from src.prompts.models import PromptVersion

def setup_module(module):
    # Ensure clean slate for storage tests
    if os.path.exists("data/storage/prompts"):
        shutil.rmtree("data/storage/prompts")

def test_promptops_lifecycle():
    manager = PromptOpsManager()
    prompt_id = "test_script_gen"
    
    # 1. Create a version
    content_v1 = "Write a script about {{topic}} for a {{audience}} audience."
    v1 = manager.versioning.create_new_version(
        prompt_id=prompt_id,
        content=content_v1,
        owner="admin",
        category="script_generation",
        change_summary="Initial prompt"
    )
    
    assert v1.version == 1
    assert v1.status == "Draft"
    
    # 2. Validate
    report = manager.validator.validate(v1)
    assert report.is_valid is True
    
    # 3. Approval Workflow
    v1 = manager.approval.request_review(v1)
    assert v1.status == "Review"
    v1 = manager.approval.approve(v1, "reviewer_joe")
    assert v1.status == "Approved"
    
    # 4. Deploy
    deployment = manager.deployment.deploy(v1, "deployer_jane")
    assert deployment.active_version == 1
    
    # 5. Template Rendering Execution
    variables = {"topic": "DHCP", "audience": "beginner"}
    active_prompt = manager.get_active_prompt(prompt_id, variables)
    assert active_prompt == "Write a script about DHCP for a beginner audience."
    
    # 6. Create Version 2
    content_v2 = "Write a highly technical script about {{topic}} for a {{audience}} audience."
    v2 = manager.versioning.create_new_version(
        prompt_id=prompt_id,
        content=content_v2,
        owner="admin",
        category="script_generation",
        change_summary="Make it technical"
    )
    assert v2.version == 2
    
    # 7. Diffing
    diff = manager.differ.generate_diff(v1, v2)
    assert "-Write a script about {{topic}}" in diff
    assert "+Write a highly technical script" in diff
    
    # 8. Deploy v2
    v2 = manager.approval.request_review(v2)
    v2 = manager.approval.approve(v2, "reviewer_joe")
    manager.deployment.deploy(v2, "deployer_jane")
    
    assert manager.get_active_prompt(prompt_id, variables) == "Write a highly technical script about DHCP for a beginner audience."
    
    # 9. Rollback to v1
    manager.rollback.rollback(prompt_id, 1, "admin")
    
    assert manager.get_active_prompt(prompt_id, variables) == "Write a script about DHCP for a beginner audience."

def test_validator_fails_unbalanced():
    manager = PromptOpsManager()
    v = PromptVersion(
        prompt_id="test",
        version=1,
        content="This has an { unbalanced brace.",
        owner="admin",
        category="test"
    )
    
    report = manager.validator.validate(v)
    assert report.is_valid is False
    assert any("Unbalanced" in err for err in report.errors)
