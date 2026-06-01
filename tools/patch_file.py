from langchain.tools import tool

# patch_file.py
# This tool allows the agent to modify the content of a file.
# It replaces specified text in the file with new text.

# Refactored `patch_file` to accept a single input parameter for compatibility.
@tool
def patch_file(file_patch_input: str) -> str:
    """Replace text inside a file. Input should be a string in the format 'path,old_text,new_text'."""
    try:
        path, old_text, new_text = file_patch_input.split(",", 2)
        with open(path, "r") as f:
            content = f.read()

        content = content.replace(old_text, new_text)

        with open(path, "w") as f:
            f.write(content)

        return "File patched successfully"
    except ValueError:
        return "Invalid input format. Use 'path,old_text,new_text'."
