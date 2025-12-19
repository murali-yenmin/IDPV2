from typing import Dict

class BasicValidator:
    @staticmethod
    def validate(extracted_data: Dict) -> Dict:
        """
        Performs basic validation on extracted data.
        Returns a dict of status and warnings.
        """
        results = {
            "is_valid": True,
            "warnings": []
        }
        
        total = extracted_data.get("total_amount")
        tax = extracted_data.get("tax_amount")
        
        if total is None:
            results["is_valid"] = False
            results["warnings"].append("Total amount not found.")
            
        if tax is not None and total is not None:
            if tax > total:
                results["is_valid"] = False
                results["warnings"].append("Tax amount is greater than total amount.")
                
        # Future: Add more complex cross-field validation
        return results
