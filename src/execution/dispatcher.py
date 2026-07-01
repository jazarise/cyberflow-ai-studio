import threading

class DistributedDispatcher:
    """Simulates distributed locking using local threading lock."""
    
    def __init__(self):
        self.locks = {}
        self.global_lock = threading.Lock()
        
    def acquire_lease(self, execution_id: str) -> bool:
        with self.global_lock:
            if execution_id in self.locks:
                return False # Already executing elsewhere
            self.locks[execution_id] = True
            return True
            
    def release_lease(self, execution_id: str):
        with self.global_lock:
            if execution_id in self.locks:
                del self.locks[execution_id]
