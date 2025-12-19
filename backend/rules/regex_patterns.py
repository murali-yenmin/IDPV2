import re

# Invoice Number Patterns
# Typically "Invoice No", "Inv #", "Bill No" followed by alphanumeric
# Use a negative lookahead to avoid matching just "No" or "Number"
INVOICE_NUMBER_REGEX = [
    r'(?i)(?:invoice|inv|bill|statement|factura|faktur|चालान|قائمة الحساب)\s*(?:no|number|#|संख्या|رقم)?[:.\-\s]+([A-Z0-9\-\/]{3,})',
    r'(?i)(?:no|#)[:.\-\s]+([A-Z0-9\-\/]{3,})',
    r'\b([A-Z0-9]{4,}(?:[\-\/][A-Z0-9]+)+)\b' # Fallback for complex patterns like INV-2023-001
]

# Date Patterns
# Support DD/MM/YYYY, MM/DD/YYYY, YYYY-MM-DD and common variations
DATE_REGEX = [
    r'(\d{2}[/\-]\d{2}[/\-]\d{4})',  # 01/01/2023 or 01-01-2023
    r'(\d{4}[/\-]\d{2}[/\-]\d{2})',  # 2023/01/01 or 2023-01-01
    r'(\d{1,2}\s+[A-Za-z]{3,}\s+\d{4})' # 01 Jan 2023
]

# Currency / Amount Patterns
# Matches amounts like 1,234.56 or 1234.56
AMOUNT_REGEX = r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'

def find_match(text, regex_list):
    for pattern in regex_list:
        match = re.search(pattern, text)
        if match:
            # Return the first capturing group if exists
            return match.group(1) if match.groups() else match.group(0)
    return None
