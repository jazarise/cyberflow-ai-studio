import pytest
from src.execution.models import ExecutionContext, ExecutionState, ApprovalStatus
from src.execution.executor import LAEEExecutor
from src.execution.state_store import StateStore
from src.execution.checkpoint import CheckpointManager
from src.execution.recovery import RecoveryManager
from src.execution.approvals import ApprovalsManager
from src.execution.dispatcher import DistributedDispatcher

@pytest.fixture
def laee_setup():
    store = StateStore()
    executor = LAEEExecutor()
    checkpointer = CheckpointManager(store)
    recovery = RecoveryManager(store)
    approvals = ApprovalsManager(checkpointer)
    dispatcher = DistributedDispatcher()
    
    return store, executor, checkpointer, recovery, approvals, dispatcher

def test_checkpoint_and_recovery(laee_setup):
    store, executor, checkpointer, recovery, _, _ = laee_setup
    
    # 1. Setup execution
    ctx = ExecutionContext(
        plan_id="plan-1",
        tenant_id="tenant-1",
        active_tasks=["task-A", "task-B"]
    )
    
    # 2. Start and take a checkpoint
    executor.start_execution(ctx)
    chk = checkpointer.take_checkpoint(ctx)
    assert len(store.store) == 1
    
    # 3. Simulate Hard Crash - wipe ctx from memory
    execution_id = ctx.execution_id
    del ctx
    
    # 4. Recover
    recovered_ctx = recovery.recover(chk.checkpoint_id)
    assert recovered_ctx is not None
    assert recovered_ctx.execution_id == execution_id
    assert recovered_ctx.state == ExecutionState.RUNNING
    
    # Task A was popped during start_execution
    assert "task-B" in recovered_ctx.active_tasks
    assert "task-A" in recovered_ctx.completed_tasks

def test_human_approval_gate(laee_setup):
    _, executor, _, _, approvals, _ = laee_setup
    
    ctx = ExecutionContext(plan_id="plan-1", tenant_id="t1")
    executor.start_execution(ctx)
    
    # Pause for approval
    req = approvals.request_approval(ctx, "task-publish", "Sensitive Action")
    assert ctx.state == ExecutionState.PENDING_APPROVAL
    
    # Deny approval
    success = approvals.resolve_approval(ctx, req.approval_id, grant=False)
    assert success is True
    assert req.status == ApprovalStatus.REJECTED
    assert ctx.state == ExecutionState.FAILED
    
    # Reset and grant
    ctx.state = ExecutionState.RUNNING
    req2 = approvals.request_approval(ctx, "task-publish", "Sensitive Action")
    
    success = approvals.resolve_approval(ctx, req2.approval_id, grant=True)
    assert success is True
    assert req2.status == ApprovalStatus.APPROVED
    assert ctx.state == ExecutionState.RUNNING

def test_distributed_dispatcher(laee_setup):
    _, _, _, _, _, dispatcher = laee_setup
    
    execution_id = "exec-cluster-1"
    
    # Worker 1 acquires lock
    assert dispatcher.acquire_lease(execution_id) is True
    
    # Worker 2 attempts to acquire same execution
    assert dispatcher.acquire_lease(execution_id) is False
    
    # Worker 1 finishes and releases
    dispatcher.release_lease(execution_id)
    
    # Worker 2 can now acquire (e.g., if worker 1 died and lock timed out in a real system)
    assert dispatcher.acquire_lease(execution_id) is True
