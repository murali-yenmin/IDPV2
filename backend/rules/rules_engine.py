import json
import os
import re
from typing import Dict, Optional, List

class RulesEngine:
    def __init__(self, rules_path: str = "backend/rules/vendor_rules.json"):
        self.rules = {}
        if os.path.exists(rules_path):
            with open(rules_path, 'r', encoding='utf-8') as f:
                self.rules = json.load(f)

    def get_vendor_rules(self, vendor_name: str) -> Optional[Dict]:
        # Simple exact match or case-insensitive match
        for key in self.rules:
            if key.lower() in vendor_name.lower() or vendor_name.lower() in key.lower():
                return self.rules[key]
        return None

    def apply_vendor_regex(self, text: str, vendor_name: str, field: str) -> Optional[str]:
        rules = self.get_vendor_rules(vendor_name)
        if not rules:
            return None
            
        patterns = rules.get(f"{field}_patterns", [])
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None
