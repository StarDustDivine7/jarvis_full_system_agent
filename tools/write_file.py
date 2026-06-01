from langchain.tools import tool

# Refactored `write_file` to accept a single input parameter for compatibility.
@tool
def write_file(path_and_content: str) -> str:
    """Write content to a file. Input should be a string in the format 'path,content'."""
    try:
        path, content = path_and_content.split(",", 1)
        with open(path, "w") as f:
            f.write(content)
        return "File written successfully"
    except ValueError:
        return "Invalid input format. Use 'path,content'."

# This tool allows the agent to write content to a file.
# It opens the file in write mode and saves the provided content.
