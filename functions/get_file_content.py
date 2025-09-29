import os
from google.genai import types

MAX_CHARS = 10000

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Reads and returns the first {MAX_CHARS} characters of the content from a specified file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file whose content should be read, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)


def get_file_content(working_directory, file_path="."):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    wd = os.path.abspath(working_directory)
    if os.path.commonpath([full_path, wd]) == wd:
        if not os.path.isfile(full_path):
            print(f'Error: File not found or is not a regular file: "{file_path}"')
            return f'Error: File not found or is not a regular file: "{file_path}"'
        with open(full_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
        print(f"file char length: {len(file_content_string)}")
        if len(file_content_string) == MAX_CHARS:
            added_info_message = (
                file_content_string
                + f'[...File "{file_path}" truncated at 10000 characters]'
            )
            print(added_info_message)
            return added_info_message
        print(file_content_string)
        return file_content_string
    else:
        print(
            f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        )
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
