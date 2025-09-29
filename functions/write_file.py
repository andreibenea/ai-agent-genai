import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write to a file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file.",
            ),
        },
        required=["file_path", "content"]
    ),
)


def write_file(working_directory, file_path, content):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    wd = os.path.abspath(working_directory)
    if os.path.commonpath([full_path, wd]) == wd:
        with open(full_path, "w") as f:
            f.write(content)
            f.close()
            print(
                f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
            )
        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    print(
        f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    )
    return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
