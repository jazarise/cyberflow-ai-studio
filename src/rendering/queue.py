import heapq
import threading
from typing import Optional
from .models import RenderJob
from .events import render_events, RenderEvent, RenderEventType

class RenderQueue:
    def __init__(self):
        self._queue = []
        self._lock = threading.Lock()

    def enqueue(self, job: RenderJob):
        with self._lock:
            # We use negative priority because heapq is a min-heap
            heapq.heappush(self._queue, job)
            
        render_events.emit(RenderEvent(
            event_type=RenderEventType.RENDER_QUEUED,
            job_id=job.job_id,
            payload={"priority": job.priority}
        ))

    def dequeue(self) -> Optional[RenderJob]:
        with self._lock:
            if not self._queue:
                return None
            return heapq.heappop(self._queue)

    def size(self) -> int:
        with self._lock:
            return len(self._queue)
