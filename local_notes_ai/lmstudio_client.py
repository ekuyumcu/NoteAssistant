import requests
import json

class LMStudioClient:
    def __init__(self, base_url="http://localhost:1234/v1", model_name="local-model"):
        """
        Initialize the LM Studio client.
        :param base_url: The base URL for the LM Studio API.
        :param model_name: The name of the model to use (often ignored by LM Studio local server).
        """
        self.base_url = base_url
        self.model_name = model_name

    def ask(self, system_prompt, user_prompt):
        """
        Send a request to LM Studio and return the response content.
        :param system_prompt: The system message to set the behavior.
        :param user_prompt: The user's question or prompt.
        :return: The string response from the model.
        """
        url = f"{self.base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
        }

        try:
            response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=60)
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['message']['content']
        except requests.exceptions.ConnectionError:
            raise Exception("Could not connect to LM Studio. Is it running on http://localhost:1234?")
        except requests.exceptions.RequestException as e:
            raise Exception(f"LM Studio API request failed: {e}")
        except (KeyError, IndexError):
            raise Exception("Unexpected response format from LM Studio. Ensure a model is loaded.")
