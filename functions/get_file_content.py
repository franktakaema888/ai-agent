import os 
import config
from google.genai import types

def get_file_content(working_directory, file_path):
    try:
        abs_file_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_file_path,file_path))
        file_present = os.path.commonpath([abs_file_path,target_file]) != abs_file_path
        if file_present:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_file):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        # attempt to open the file
        with open(target_file,'r') as f:
            content = f.read(config.MAX_CHARS)
            if f.read(config.MAX_CHARS + 1):
                content += f'[...File "{target_file}" truncated at {config.MAX_CHARS} characters]'
            
            return content

    except Exception as e:
        return f"Error reading files: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the contents of a file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory",
            ),
        },
        required=["file_path"],
    ),
)