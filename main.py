import sys
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file


def main():
    load_dotenv()

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_write_file,
            schema_run_python_file,
        ]
    )
    for i in range(20):
        content = generate_content(client, messages, verbose, available_functions)
        print(f"{i}content:\n{content}")
        if type(content) == str:
            break


def generate_content(client, messages, verbose, available_functions):
    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
When a user asks you to fix a bug, you should check the root directory (or provided directory) for files that might be causing the bug, identify a solution and apply it (you'll need to rewrite the entire file correctly as there's no editing option).
"""
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt, tools=[available_functions]
        ),
    )
    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)
    print("Response:")
    if response.function_calls:
        print(f"function calls:{response.function_calls}")
        for func_call in response.function_calls:
            if verbose:
                print(f"Calling function: {func_call.name}({func_call.args})")
            else:
                print(f" - Calling function: {func_call.name}")
            func_result = call_function(func_call, verbose)
            try:
                if func_result.parts[0].function_response.response and verbose:
                    print(f"-> {func_result.parts[0].function_response.response}")
            except:
                raise Exception("error")
            for candidate in response.candidates:
                print(f"candidate content:\n{candidate.content}")
                messages.append(candidate.content)
            new_message = types.Content(
                role="user",
                parts=[
                    types.Part(
                        text=str(func_result.parts[0].function_response.response)
                    )
                ],
            )
            print(f"new message:\n{new_message}")
            messages.append(new_message)
            print(f"messages:\n{messages}")
    else:
        print(response.text)
        return response.text


def call_function(func_call, verbose=False):
    working_directory = os.path.abspath("./calculator")
    print(f"wd in call_function(): {working_directory}")
    print(f"verbose in call func is: {verbose}")
    match func_call.name:
        case "run_python_file":
            print("running python file..")
            try:
                result = run_python_file(
                    working_directory,
                    func_call.args["file_path"],
                    func_call.args["args"],
                )
                return types.Content(
                    role="tool",
                    parts=[
                        types.Part.from_function_response(
                            name=func_call.name,
                            response={"result": result},
                        )
                    ],
                )
            except:
                result = run_python_file(working_directory, func_call.args["file_path"])
                return types.Content(
                    role="tool",
                    parts=[
                        types.Part.from_function_response(
                            name=func_call.name,
                            response={"result": result},
                        )
                    ],
                )
        case "get_file_content":
            print("getting file contents..")
            result = get_file_content(working_directory, func_call.args["file_path"])
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=func_call.name,
                        response={"result": result},
                    )
                ],
            )
        case "get_files_info":
            print("getting folder contents..")
            try:
                result = get_files_info(working_directory, func_call.args["directory"])
            except:
                result = get_files_info(working_directory)
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=func_call.name,
                        response={"result": result},
                    )
                ],
            )
        case "write_file":
            print("writing to file..")
            result = write_file(
                working_directory,
                func_call.args["file_path"],
                func_call.args["content"],
            )
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=func_call.name,
                        response={"result": result},
                    )
                ],
            )
        case _:
            print("general case matched")
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=func_call.name,
                        response={"error": f"Unknown function: {func_call.name}"},
                    )
                ],
            )


if __name__ == "__main__":
    main()
