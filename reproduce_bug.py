
def mock_extract_text(result):
    extracted_data = []
    if result and result[0]:
        for line in result[0]:
            try:
                box = line[0]
                # Defensive check for text and confidence unpacking
                content = line[1]
                if isinstance(content, (list, tuple)) and len(content) >= 2:
                    text, confidence = content[0], content[1]
                elif isinstance(content, (list, tuple)) and len(content) == 1:
                    text, confidence = content[0], 0.0
                else:
                    text, confidence = content, 0.0
                    
                extracted_data.append({
                    "text": text,
                    "confidence": float(confidence),
                    "bbox": box
                })
            except Exception as e:
                print(f"Caught unexpected error: {e}")
                return None
    return extracted_data

# Case 1: Standard PaddleOCR output (Works)
standard_result = [[
    [[[10, 10], [100, 10], [100, 50], [10, 50]], ("INVOICE", 0.99)]
]]
print("Testing standard result...")
res = mock_extract_text(standard_result)
if res: print(f"Success: {res[0]['text']}, {res[0]['confidence']}")

# Case 2: Missing confidence (Should work now)
buggy_result = [[
    [[[10, 10], [100, 10], [100, 50], [10, 50]], ("INVOICE",)]
]]
print("\nTesting buggy result (missing confidence)...")
res = mock_extract_text(buggy_result)
if res: print(f"Success: {res[0]['text']}, {res[0]['confidence']}")

# Case 3: Result is just a string in line[1] (Should work now)
buggy_result_2 = [[
    [[[10, 10], [100, 10], [100, 50], [10, 50]], "I"]
]]
print("\nTesting buggy result (line[1] is a single char string)...")
res = mock_extract_text(buggy_result_2)
if res: print(f"Success: {res[0]['text']}, {res[0]['confidence']}")

# Case 4: line[1] is a list with 1 element (Should work now)
buggy_result_3 = [[
    [[[10, 10], [100, 10], [100, 50], [10, 50]], ["INVOICE"]]
]]
print("\nTesting buggy result (line[1] is a list with 1 element)...")
res = mock_extract_text(buggy_result_3)
if res: print(f"Success: {res[0]['text']}, {res[0]['confidence']}")
