from .models import WorkflowState

class StateTransitionError(Exception):
    pass

class StateMachine:
    VALID_TRANSITIONS = {
        WorkflowState.PENDING: [WorkflowState.LESSON_SELECTED, WorkflowState.RESEARCHING, WorkflowState.FAILED],
        WorkflowState.LESSON_SELECTED: [WorkflowState.GENERATING_CONTENT, WorkflowState.FAILED],
        WorkflowState.GENERATING_CONTENT: [WorkflowState.CONTENT_GENERATED, WorkflowState.FAILED],
        WorkflowState.CONTENT_GENERATED: [WorkflowState.QUALITY_ASSURANCE, WorkflowState.FAILED],
        WorkflowState.QUALITY_ASSURANCE: [WorkflowState.LOCALIZATION, WorkflowState.VISUAL_PLANNING, WorkflowState.FAILED, WorkflowState.GENERATING_CONTENT],
        WorkflowState.LOCALIZATION: [WorkflowState.FAILED, WorkflowState.COMPLETED],
        WorkflowState.VISUAL_PLANNING: [WorkflowState.VOICE_GENERATING, WorkflowState.RENDERING, WorkflowState.FAILED],
        WorkflowState.VOICE_GENERATING: [WorkflowState.VOICE_READY, WorkflowState.FAILED],
        WorkflowState.VOICE_READY: [WorkflowState.THUMBNAILS_GENERATING, WorkflowState.FAILED],
        WorkflowState.THUMBNAILS_GENERATING: [WorkflowState.THUMBNAILS_READY, WorkflowState.FAILED],
        WorkflowState.THUMBNAILS_READY: [WorkflowState.RENDERING, WorkflowState.FAILED],
        WorkflowState.RENDERING: [WorkflowState.RENDERED, WorkflowState.FAILED],
        WorkflowState.RENDERED: [WorkflowState.SUBTITLES, WorkflowState.WAITING_REVIEW, WorkflowState.FAILED],
        WorkflowState.SUBTITLES: [WorkflowState.WAITING_REVIEW, WorkflowState.FAILED],
        WorkflowState.WAITING_REVIEW: [WorkflowState.APPROVED, WorkflowState.REJECTED],
        WorkflowState.APPROVED: [WorkflowState.EXPERIMENT_PLANNING, WorkflowState.PUBLISHING],
        WorkflowState.EXPERIMENT_PLANNING: [WorkflowState.VARIANTS_GENERATING, WorkflowState.PUBLISHING, WorkflowState.FAILED],
        WorkflowState.VARIANTS_GENERATING: [WorkflowState.EXPERIMENT_SCHEDULING, WorkflowState.FAILED],
        WorkflowState.EXPERIMENT_SCHEDULING: [WorkflowState.EXPERIMENT_RUNNING, WorkflowState.FAILED],
        WorkflowState.EXPERIMENT_RUNNING: [WorkflowState.EXPERIMENT_ANALYZING, WorkflowState.FAILED],
        WorkflowState.EXPERIMENT_ANALYZING: [WorkflowState.PUBLISHING, WorkflowState.FAILED],
        WorkflowState.REJECTED: [WorkflowState.COMPLETED, WorkflowState.GENERATING_CONTENT, WorkflowState.RENDERING],
        WorkflowState.PUBLISHING: [WorkflowState.PUBLISHED, WorkflowState.FAILED],
        WorkflowState.PUBLISHED: [WorkflowState.ANALYTICS, WorkflowState.FAILED],
        WorkflowState.ANALYTICS: [WorkflowState.LEARNING, WorkflowState.FAILED],
        WorkflowState.LEARNING: [WorkflowState.COMPLETED, WorkflowState.FAILED],
        WorkflowState.FAILED: [
            WorkflowState.PENDING, WorkflowState.LESSON_SELECTED, 
            WorkflowState.GENERATING_CONTENT, WorkflowState.RENDERING, 
            WorkflowState.PUBLISHING
        ],
        WorkflowState.COMPLETED: [],
        
        # Research Lifecycle
        WorkflowState.RESEARCHING: [WorkflowState.ANALYZING_TRENDS, WorkflowState.FAILED],
        WorkflowState.ANALYZING_TRENDS: [WorkflowState.CLUSTERING_TOPICS, WorkflowState.FAILED],
        WorkflowState.CLUSTERING_TOPICS: [WorkflowState.SCORING_OPPORTUNITIES, WorkflowState.FAILED],
        WorkflowState.SCORING_OPPORTUNITIES: [WorkflowState.EDITORIAL_REVIEW, WorkflowState.FAILED],
        WorkflowState.EDITORIAL_REVIEW: [WorkflowState.RESEARCH_COMPLETED, WorkflowState.FAILED],
        WorkflowState.RESEARCH_COMPLETED: [],
    }

    @classmethod
    def validate_transition(cls, current_state: WorkflowState, new_state: WorkflowState):
        if new_state not in cls.VALID_TRANSITIONS.get(current_state, []):
            raise StateTransitionError(f"Invalid transition from {current_state.value} to {new_state.value}")
