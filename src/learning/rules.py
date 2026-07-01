import logging
from typing import Dict, Any, List
from .models import OptimizationRule

logger = logging.getLogger(__name__)

class RuleEngine:
    def __init__(self):
        self.active_rules: List[OptimizationRule] = []
        
    def apply_rules(self, rules: List[OptimizationRule]):
        self.active_rules = rules
        logger.info(f"Applied {len(rules)} optimization rules.")
        
    def get_config_override(self, category: str, key: str) -> Any:
        for rule in self.active_rules:
            if rule.category.value == category and rule.config_key == key:
                return rule.suggested_value
        return None
