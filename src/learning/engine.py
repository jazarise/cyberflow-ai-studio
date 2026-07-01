import logging
from typing import List, Dict, Any
from .prompt_learning import PromptOptimizer
from .visual_learning import VisualOptimizer
from .workflow_learning import WorkflowOptimizer
from .validator import RecommendationValidator
from .versioning import VersionManager
from .rules import RuleEngine
from .models import LearningRecommendation

logger = logging.getLogger(__name__)

class LearningEngine:
    def __init__(self):
        self.prompt_opt = PromptOptimizer()
        self.visual_opt = VisualOptimizer()
        self.workflow_opt = WorkflowOptimizer()
        self.validator = RecommendationValidator()
        self.versioning = VersionManager()
        self.rule_engine = RuleEngine()
        
    def generate_recommendations(self, historical_data: List[Dict[str, Any]]) -> List[LearningRecommendation]:
        recs = []
        recs.extend(self.prompt_opt.analyze_history(historical_data))
        recs.extend(self.visual_opt.analyze_history(historical_data))
        recs.extend(self.workflow_opt.analyze_history(historical_data))
        
        valid_recs = [r for r in recs if self.validator.validate(r)]
        return valid_recs
        
    def approve_recommendations(self, recs: List[LearningRecommendation]):
        rules = [r.rule for r in recs]
        self.rule_engine.apply_rules(rules)
        return self.versioning.commit(rules, baseline={"mock": "data"})
