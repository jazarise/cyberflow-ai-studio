import logging
from typing import Dict, Any
from .models import Dataset, QualityReport
from .events import edp_events, EDPEvent, EDPEventType

logger = logging.getLogger(__name__)

class QualityValidator:
    """Evaluates dataset quality and emits reports."""
    
    def evaluate(self, dataset: Dataset, data_sample: list[Dict[str, Any]]) -> QualityReport:
        # MOCK QUALITY LOGIC
        issues = []
        completeness = 1.0
        
        # Simple mock check
        for row in data_sample:
            if None in row.values():
                completeness -= 0.1
                issues.append("Null values detected.")
                
        score = max(0.0, completeness)
        dataset.quality_score = score
        
        report = QualityReport(
            dataset_id=dataset.dataset_id,
            version_number=dataset.current_version,
            completeness=completeness,
            overall_score=score,
            issues=issues
        )
        
        edp_events.emit(EDPEvent(
            event_type=EDPEventType.QUALITY_VALIDATED,
            dataset_id=dataset.dataset_id,
            version=dataset.current_version,
            quality_score=score
        ))
        
        if score < 0.8:
            edp_events.emit(EDPEvent(
                event_type=EDPEventType.QUALITY_CHECK_FAILED,
                dataset_id=dataset.dataset_id,
                payload={"issues": issues}
            ))
            
        return report
