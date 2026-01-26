import ollama
import time
import subprocess
import socket
import os
from config import MAX_RETRIES, RETRY_DELAY


class OllamaClient:
    def __init__(self, model: str):
        self.model = model
        self.max_retries = MAX_RETRIES
        self.retry_delay = RETRY_DELAY
        self._ensure_server_running()

    def _is_server_running(self, host="localhost", port=11434) -> bool:
        """Check if the Ollama server is responding on its default port."""
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except (socket.timeout, ConnectionRefusedError):
            return False

    def _ensure_server_running(self):
        """Ensure the Ollama server is running, attempting to start it if not."""
        if self._is_server_running():
            return

        print("Ollama server appears to be offline. Attempting to start...")
        try:
            # Start Ollama server as a background process
            # We use subprocess.Popen and redirect output to /dev/null to keep it backgrounded
            with open(os.devnull, "wb") as devnull:
                subprocess.Popen(
                    ["ollama", "serve"],
                    stdout=devnull,
                    stderr=devnull,
                    preexec_fn=os.setpgrp,  # Start in a new process group to keep it running
                )

            # Wait for the server to start
            max_wait = 30
            waited = 0
            while waited < max_wait:
                if self._is_server_running():
                    print("Ollama server started successfully.")
                    return
                time.sleep(1)
                waited += 1

            print("Warning: Ollama server start timed out. Requests might still fail.")
        except Exception as e:
            print(f"Error attempting to start Ollama server: {e}")

    def generate(self, prompt: str, max_tokens: int = 4096) -> str:
        """
        Generate response from Ollama with retry logic.

        Args:
            prompt: The prompt to send to Ollama
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response

        Raises:
            Exception: If all retries fail
        """
        attempt = 0
        while attempt < self.max_retries:
            attempt += 1
            try:
                response = ollama.generate(
                    model=self.model,
                    prompt=prompt,
                    options={
                        "num_predict": max_tokens,
                        "temperature": 0.3,
                        "top_p": 0.9,
                        "seed": abs(hash(prompt)) % 10000,
                    },
                    keep_alive=3600,
                )
                text = response.get("response", "").strip()
                if text:
                    return text
                raise ValueError("Empty response received")

            except Exception as e:
                if attempt == self.max_retries:
                    raise Exception(
                        f"Ollama generation failed after {self.max_retries} attempts: {str(e)}"
                    )
                time.sleep(self.retry_delay * attempt)

    def extract_json(self, prompt: str, max_tokens: int = 2048) -> dict:
        """
        Extract JSON from Ollama response.

        Args:
            prompt: The prompt to send to Ollama
            max_tokens: Maximum tokens to generate

        Returns:
            Parsed JSON dictionary

        Raises:
            Exception: If JSON parsing fails or generation fails
        """
        response = self.generate(prompt, max_tokens)

        try:
            return self._parse_json(response)
        except Exception as e:
            raise Exception(f"JSON parsing failed: {str(e)}. Response: {response}")

    def _parse_json(self, response: str) -> dict:
        """
        Try multiple ways to parse JSON from response.
        """
        import json

        response = response.strip()

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try to extract JSON from markdown code blocks
        if "```json" in response:
            start = response.find("```json")
            end = response.find("```", start + 7)
            if end != -1:
                response = response[start + 7 : end].strip()

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try to find first [ and last ]
        if "[{" in response:
            start = response.find("[{")
            end = response.rfind("}]") + 2
            if start != -1 and end != 1:
                response = response[start:end]

        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Could not parse JSON: {str(e)}. Response: {response}", e.doc, e.pos
            )
