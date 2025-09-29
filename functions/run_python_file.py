import os, subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file within the working directory and returns the output from the interpreter.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional arguments to pass to the Python file.",
                ),
                description="Optional arguments to pass to the Python file.",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    wd = os.path.abspath(working_directory)
    if os.path.commonpath([full_path, wd]) != wd:
        print(
            f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        )
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(full_path):
        print(f'Error: File "{file_path}" not found.')
        return f'Error: File "{file_path}" not found.'
    if not full_path.endswith(".py"):
        print(f'Error: "{file_path}" is not a Python file.')
        return f'Error: "{file_path}" is not a Python file.'
    try:
        commands = ["python", full_path]
        if args:
            commands.extend(args)
        completed_process = subprocess.run(
            commands,
            timeout=30,
            stderr=subprocess.STDOUT,
            stdout=subprocess.PIPE,
            text=True,
            cwd=wd,
        )
        completed_process.stderr = f"STDERR:{completed_process.stderr}"
        if not completed_process.stdout:
            print(f"No output produced.")
            return f"No output produced."
        completed_process.stdout = f"STDOUT:\n{completed_process.stdout}"
        print(completed_process.stdout)
        return f"{completed_process.stdout}"
    except Exception as e:
        return f"Error: executing Python file: {e}"
