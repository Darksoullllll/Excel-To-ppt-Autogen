import subprocess
import re
import os
import sys
import tempfile


def extract_python_code(text: str) -> str:
    """
    Extracts Python code from agent output.
    Assumes code is in markdown ```python ``` block or plain.
    """
    code_block = re.search(r"```python(.*?)```", text, re.DOTALL)
    if code_block:
        return code_block.group(1).strip()
    return text.strip()


def run_generated_code(code: str):
    """
    Saves code to temp file and runs it using subprocess.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as f:
        f.write(code)
        temp_file_path = f.name

    print(f"🚀 Executing generated code: {temp_file_path}")

    try:
        result = subprocess.run(
            [sys.executable, temp_file_path],
            capture_output=True,
            text=True,
            check=True
        )
        print("✅ Execution Output:\n", result.stdout)
    except subprocess.CalledProcessError as e:
        print("❌ Execution Failed:")
        print(e.stderr)
    finally:
        os.remove(temp_file_path)
    print(f"🗑️ Deleted temp file: {temp_file_path}")