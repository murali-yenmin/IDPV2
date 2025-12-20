
# Multi-Language Keyword Mapping for Invoice Extraction
# Supports: English, Hindi, Tamil, Arabic, Indonesian

KEYWORD_MAP = {
    "invoice_no": [
        "Invoice No", "Invoice #", "Inv No", "Bill No", "Invoice Number", 
        "Factura No", "चालान संख्या", "فاتورة رقم", "விலைப்பட்டியல் எண்",
        "Nomor Faktur", "No. Faktur"
    ],
    "invoice_date": [
        "Date", "Invoice Date", "Billing Date", "Inv Date", 
        "तारीख", "दिनांक", "التاريخ", "தேதி", "Tanggal"
    ],
    "vendor_name": [
        "From", "Vendor", "Seller", "Supplier", 
        "विक्रेता", "البائع", "விற்பனையாளர்", "Penjual", "Pemasok"
    ],
    "total_amount": [
        "Total", "Grand Total", "Amount Due", "Net Amount", "Total Amount",
        "कुल", "المجموع", "மொத்தம்", "Total Keseluruhan", "Jumlah Total"
    ],
    "subtotal": [
        "Subtotal", "Sub-total", "Net Amount", 
        "उपकुल", "المجموع الفرعي", "சப்டோட்டல்", "Subtotal"
    ],
    "tax_amount": [
        "Tax", "VAT", "GST", "Sales Tax", "Tax Amount",
        "कर", "ضريبة", "வரி", "Pajak"
    ]
}

TABLE_HEADERS = {
    "description": ["Description", "Item", "Product", "Service", "विवरण", "الوصف", "விளக்கம்", "Deskripsi"],
    "qty": ["Qty", "Quantity", "Unit", "मात्रा", "الكمية", "அளவு", "Jumlah", "Qty"],
    "unit_price": ["Price", "Unit Price", "Rate", "दर", "السعر", "விலை", "Harga Satuan"],
    "amount": ["Amount", "Total", "Line Total", "राशि", "المبلغ", "தொகை", "Jumlah"]
}
