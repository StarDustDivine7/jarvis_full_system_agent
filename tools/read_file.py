from langchain.tools import tool

@tool
def read_file(path: str):
    """Read file content

    This tool allows the agent to read the content of a file.
    It opens the file in read mode and returns its content.
    """
    with open(path, "r") as f:
        return f.read()
