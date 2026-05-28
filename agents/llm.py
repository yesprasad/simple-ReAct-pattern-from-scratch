import requests


# Ollama exposes llms using the below
OLLAMA_URL = "http://localhost:11434/api/chat"

# I have locally on my mac m4 qwen 2.5 with 7b parameters.
MODEL_NAME = "qwen2.5:7b"


def call_llm(messages: list[dict]) -> str:
    """
    Takes in a list of messages and Sends them to Ollama and returns the assistant's reply.

    The messages list uses this structure:
    [
        {"role": "system",    "content": "You are a helpful agent..."},
        {"role": "user",      "content": "What is the capital of France?"},
        {"role": "assistant", "content": "Thought: I should search for this..."},
        {"role": "user",      "content": "Observation: Paris is the capital..."},
    ]

    The LLM reads the entire history and generates the next message.

    Args:
        messages: List of message dicts with 'role' and 'content' keys

    Returns:
        The assistant's response text as a string
    """

    payload = {
        "model": MODEL_NAME,
        "messages": messages,  # the full conversation history
        "stream": False,       # wait for the complete response
        "options": {
            "temperature": 0.1,  # low temperature = more deterministic, less creative
                                 # important for structured output like Thought/Action/...
            "stop": ["Observation:"]  # force the LLM to stop when it expects tool output
        }
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )
        response.raise_for_status()

        data = response.json()

        # The chat endpoint returns: {"message": {"role": "assistant", "content": "..."}}
        return data["message"]["content"].strip()

    except requests.exceptions.ConnectionError:
        raise Exception(
            "Cannot connect to Ollama. Make sure it is running.\n"
            "Start it with: ollama serve or ollama run qwen2.5:7b if you have multiple models"
        )

    except requests.exceptions.Timeout:
        raise Exception(
            "Ollama timed out. The model may be loading — wait a moment and retry."
        )

    except KeyError:
        raise Exception(
            f"Unexpected response format from Ollama: {data}"
        )


# # Temporary test
if __name__ == "__main__":
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Be brief."},
        {"role": "user",   "content": "what is the capital of telangana?"}
    ]
    response = call_llm(messages)
    print(f"LLM said: {response}")