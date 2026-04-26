from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

MAX_ITERATIONS = 20

def generate_content(client, messages, args):
    try:
        for iteration in range(MAX_ITERATIONS):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                    temperature=0,
                ),
            )

            if response.usage_metadata is None:
                raise RuntimeError("API usage detail unavailable")

            if args.verbose:
                print(f"""
Iteration: {iteration + 1}
User prompt: {args.user_prompt}
Prompt tokens: {response.usage_metadata.prompt_token_count}
Response tokens: {response.usage_metadata.candidates_token_count}
""")

            # 1. Add model response candidates to conversation history
            if response.candidates:
                for candidate in response.candidates:
                    if candidate.content:
                        messages.append(candidate.content)

            # 2. If model wants to call functions, execute them
            if response.function_calls:
                function_responses = []

                for function_call in response.function_calls:
                    function_call_result = call_function(function_call, args.verbose)

                    if not function_call_result.parts:
                        raise RuntimeError("Function call result has no parts")

                    function_response = function_call_result.parts[0].function_response

                    if function_response is None:
                        raise RuntimeError("Function response is None")

                    if function_response.response is None:
                        raise RuntimeError("Function response has no response data")

                    function_responses.append(function_call_result.parts[0])

                    if args.verbose:
                        print(f"-> {function_response.response}")

                # 3. Add tool/function results back into messages
                messages.append(
                    types.Content(
                        role="user",
                        parts=function_responses,
                    )
                )

                # Continue loop so model can read tool result and respond
                continue

            # 4. No function calls means final response
            print(f"Response:\n{response.text}")
            return

        # 5. Loop limit reached
        print("Error: Agent reached maximum iterations without producing a final response.")

    except Exception as e:
        print("Error during API call:", e)