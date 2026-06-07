import re

def extract_main(code):
    match = re.search(r'main\s*\(.*?\)\s*{(.*)}', code, re.DOTALL)
    return match.group(1) if match else code


# ================= PRINT FORMAT =================
def convert_to_fstring(content):
    parts = re.split(r'\s*\+\s*', content)
    result = ""

    for part in parts:
        part = part.strip()

        if part.startswith('"') and part.endswith('"'):
            result += part[1:-1]
        else:
            result += f"{{{part.strip()}}}"

    if "{" not in result:
     return f'print("{result}")'
    return f'print(f"{result}")'


# ================= RULE-BASED =================
def rule_based(code):

    code = code.replace("\\n", "\n")
    code = code.strip()

    # Remove imports
    code = re.sub(r'import\s+java\..*?;', '', code)

    # Remove class wrapper
    code = re.sub(r'public\s+class\s+\w+\s*{', '', code)

    # Remove main method
    code = re.sub(r'public\s+static\s+void\s+main\s*\(.*?\)\s*{', '', code)

    # Comments
    code = re.sub(r'//(.*)', r'#\1', code)
    code = re.sub(r'/\*(.*?)\*/', lambda m: '"""\n' + m.group(1).strip() + '\n"""', code, flags=re.DOTALL)

    # Print
    code = re.sub(r'System\.out\.println\((.*?)\);', r'print(\1)', code)
    code = re.sub(r'System\.out\.print\((.*?)\);', r'print(\1, end="")', code)

    # Boolean
    code = code.replace("true", "True").replace("false", "False")

    # Scanner input
    code = re.sub(r'Scanner\s+\w+\s*=\s*new Scanner\(System\.in\);', '', code)
    code = re.sub(r'\w+\.nextInt\(\)', 'int(input())', code)
    code = re.sub(r'\w+\.nextLine\(\)', 'input()', code)

    # Remove types
    code = re.sub(r'\b(int|float|double|String|char|boolean)\s+', '', code)

    # Arrays
    code = re.sub(r'(\w+)\s*=\s*{(.*?)};', r'\1 = [\2]', code)

    # If/Else
    code = re.sub(r'if\s*\((.*?)\)', r'if \1:', code)
    code = re.sub(r'else', r'else:', code)

    # Functions
    code = re.sub(r'public\s+static\s+\w+\s+(\w+)\((.*?)\)', r'def \1(\2):', code)

    # Object Creation
    code = re.sub(
    r'(\w+)\s+(\w+)\s*=\s*new\s+(\w+)\((.*?)\)',
    r'\2 = \3(\4)',
    code
    )

    # this -> self
    code = code.replace("this.", "self.")

    # Methods without return type
    code = re.sub(
    r'void\s+(\w+)\((.*?)\)',
    r'def \1(self, \2):',
    code
    )

    # Constructor
    code = re.sub(
    r'(\w+)\((.*?)\)\s*{',
    r'def __init__(self, \2):',
    code
    )

    # While
    code = re.sub(r'while\s*\((.*?)\)', r'while \1:', code)

    # FOR LOOP (improved)
    def convert_for(match):
        var, start, op, end, inc = match.groups()

        if op == "<":
            stop = end
        elif op == "<=":
            stop = str(int(end) + 1)
        else:
            stop = end

        step = 1
        if "--" in inc:
            step = -1
        elif "+=" in inc:
            step = inc.split("=")[1].strip()

        return f'for {var} in range({start}, {stop}, {step}):'

    code = re.sub(
        r'for\s*\(\s*(\w+)\s*=\s*(\d+);\s*\1\s*([<>]=?)\s*(\d+);\s*\1\s*(\+\+|--|\+=\s*\d+)\)',
        convert_for,
        code
    )

    # Increment
    code = re.sub(r'(\w+)\+\+', r'\1 += 1', code)

    # Convert print to f-string
    code = re.sub(r'print\((.*?)\)', lambda m: convert_to_fstring(m.group(1)), code)

    # Remove symbols
    code = code.replace(";", "")
    code = code.replace("{", "")
    code = code.replace("}", "")

    # ===== CLEAN + INDENT =====
    lines = code.splitlines()
    clean = []
    indent = 0

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line.startswith("else:"):
            indent -= 1

        clean.append("    " * indent + line)

        if line.endswith(":"):
            indent += 1

    return "\n".join(clean)

# ================= FINAL CONVERTER =================
def convert_code(code):

    try:
        # EMPTY
        if not code.strip():
            return {
                "status": "error",
                "message": "⚠️ Please enter Java code to convert.\n\n💡 Tip: Paste your Java program in the input box."
            }

        # UNSUPPORTED
        unsupported = [
            ("Thread", "Multithreading"),
            ("synchronized", "Synchronization"),
            ("Socket", "Networking"),
            ("JNI", "Native Interface"),
            ("extends Thread", "Thread class"),
            ("implements Runnable", "Runnable interface")
        ]

        for key, name in unsupported:
            if key in code:
                return {
                    "status": "error",
                    "message": f"❌ Oops! {name} is not supported.\n\n💡 Try simple Java programs."
                }

        # CONVERT
        result = rule_based(code)

        # FAILED
        if not result or len(result.strip()) < 5:
            return {
                "status": "error",
                "message": "❌ Unable to convert this code.\n\n💡 Check syntax or simplify the program."
            }

        # PARTIAL
        complex_keywords = ["class", "extends", "implements"]

        if any(k in code for k in complex_keywords) and "print" not in result:
         return {
        "status": "partial",
        "message": "⚠️ Partial conversion done.\n\n💡 Some advanced features may not be converted.",
        "converted_code": result
    }

        # SUCCESS
        return {
            "status": "success",
            "converted_code": result
        }

    except Exception:
        return {
            "status": "error",
            "message": "⚠️ Something went wrong.\n\n💡 Please try again with valid Java code."
        }