"""Fix corrupted type annotations in backend_api.py"""
import re

# Read the file
with open('backend_api.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix patterns:
# 1. for var: type in ... -> for var in ...
content = re.sub(r'for (\w+): \w+ in ', r'for \1 in ', content)

# 2. with ... as var: type: -> with ... as var:
content = re.sub(r'with (.+) as (\w+): [^:]+:', r'with \1 as \2:', content)

# 3. except Exception as e: Exception: -> except Exception as e:
content = re.sub(r'except Exception as (\w+): Exception:', r'except Exception as \1:', content)

# Write back
with open('backend_api.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Fixed all corrupted type annotations in backend_api.py")
