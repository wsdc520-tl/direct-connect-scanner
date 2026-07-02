
import os

kt_path = r'D:\Docs\DigitalHumanTV\app\src\main\java\com\digitalhuman\tv\MainActivity.kt'

with open(kt_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix Line 128 (index 127): DPad evaluateJavascript call
# Current broken: "if(window.handleDPad) window.handleDPad('\'' + direction + '\'');", null
# New: Use Kotlin string template with escaped quotes
lines[127] = '                        "if(window.handleDPad) window.handleDPad(\'\'," + direction + ",\'\')", null\n'

# Fix Line 128 - wait, let me think about the JS more carefully
# The JS we want to execute: if(window.handleDPad) window.handleDPad('up');
# In Kotlin: "if(window.handleDPad) window.handleDPad('" + direction + "');"
# But the single quotes inside the Kotlin string need escaping
# Kotlin: use backslash to escape single quotes inside double-quoted strings
# Actually in Kotlin, single quotes in double-quoted strings don't need escaping
# The issue was the previous code had malformed escape sequences

# Let me use a different approach: triple-quoted Kotlin string or just simple concat
# "if(window.handleDPad) window.handleDPad('" + direction + "');"
# This is valid Kotlin - single quotes don't need escaping in double-quoted strings
lines[127] = '                        "if(window.handleDPad) window.handleDPad('" + direction + "');" , null\n'

# Hmm, but in Python this is also tricky. Let me use a different approach.
# Use format or just be very explicit.

# Actually the simplest valid Kotlin for this:
# webView.evaluateJavascript("if(window.handleDPad) window.handleDPad('" + direction + "');", null)
# In the Kotlin source file, this should be:
# "if(window.handleDPad) window.handleDPad('" + direction + "');", null

# Single quote ' does NOT need escaping in Kotlin double-quoted strings
# The problem was the previous code had \\'\\' which is broken

# For Python writing to file, single quotes in the string are fine
js_line = '                        "if(window.handleDPad) window.handleDPad(\'' + direction + "');" , null\n'
# Wait, this is Python code, not Kotlin. I need to write the Kotlin line as-is.
# The Kotlin line I want: 
#                         "if(window.handleDPad) window.handleDPad('" + direction + "');", null
# In Python, to write this, I need to handle the ' inside the string

kotlin_line = '                        "if(window.handleDPad) window.handleDPad(\'' + "direction" + '\')" , null\n'
# No no, this is getting confused. Let me use raw string parts.

# What I want in the .kt file (verbatim characters):
#                         "if(window.handleDPad) window.handleDPad('" + direction + "');", null
# Characters: ...handleDPad('..." + direction + "...');
# In Python to write this line:
kt_dpad = '                        ' + "\"if(window.handleDPad) window.handleDPad('" + '" + direction + "' + "\"');", null\n"

# Let me verify by printing what we'd write
print("Kotlin DPad line would be:")
print(repr(kt_dpad))

# Expected: '"if(window.handleDPad) window.handleDPad(\'" + direction + "\');", null\n'
# Wait - in the actual .kt file, the line should read:
#                         "if(window.handleDPad) window.handleDPad('" + direction + "');", null

# Let me just construct it character by character
prefix = '                        '  # 24 spaces indent
# The Kotlin string: "if(window.handleDPad) window.handleDPad('"
# Then: + direction +
# Then: "');"
# Then: , null
kt_dpad = prefix + '"if(window.handleDPad) window.handleDPad(\'' + '" + direction + ' + "'");" , null\n'
# Still confusing. Let me use f-string with explicit parts
part1 = prefix + '"if(window.handleDPad) window.handleDPad('
part2 = "'"  # single quote
part3 = '"' + ' + direction + ' + '"'
part4 = "');"
part5 = ', null\n'
kt_dpad = part1 + part2 + part3 + part4 + part5

print("\nAssembled Kotlin DPad line:")
print(repr(kt_dpad))
print("\nRendered:")
print(kt_dpad)
