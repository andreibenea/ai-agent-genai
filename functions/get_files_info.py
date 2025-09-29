import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    full_path = os.path.abspath(os.path.join(working_directory, directory))
    wd = os.path.abspath(working_directory)
    if os.path.commonpath([full_path, wd]) == wd:
        print(f"wd ({wd}) is the shortest path, not full_path ({full_path})")
        if not os.path.isdir(full_path):
            print(f'Error: "{directory}" is not a directory')
            return f'Error: "{directory}" is not a directory'
        print(f"Result for current directory ({full_path}):")
        folder_contents = os.listdir(full_path)
        print(folder_contents)
        for item in folder_contents:
            path_end = os.path.abspath(os.path.join(full_path, item))
            size = os.path.getsize(path_end)
            is_dir = os.path.isdir(path_end)
            print(f" - {item}: file_size={size} bytes, is_dir={is_dir}")
        return folder_contents
    else:
        print(
            f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        )
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
