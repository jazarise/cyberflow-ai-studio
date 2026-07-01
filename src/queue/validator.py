from .models import QueueType

class InvalidQueueTransitionError(Exception):
    pass

class QueueValidator:
    VALID_TRANSITIONS = {
        QueueType.PENDING: [QueueType.PROCESSING, QueueType.FAILED],
        QueueType.PROCESSING: [QueueType.REVIEW, QueueType.PUBLISHING, QueueType.COMPLETED, QueueType.FAILED],
        QueueType.REVIEW: [QueueType.PUBLISHING, QueueType.FAILED],
        QueueType.PUBLISHING: [QueueType.COMPLETED, QueueType.FAILED],
        QueueType.FAILED: [QueueType.PENDING, QueueType.PROCESSING, QueueType.PUBLISHING],
        QueueType.COMPLETED: []
    }

    @classmethod
    def validate_transition(cls, current: QueueType, target: QueueType):
        if target not in cls.VALID_TRANSITIONS.get(current, []):
            raise InvalidQueueTransitionError(f"Cannot transition job from {current.value} to {target.value}")
