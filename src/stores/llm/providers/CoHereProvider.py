import logging

import cohere

from ..LLMEnum import CohereEnum, DocumentTypeEnum
from ..LLMInterface import LLMInterface


class CoHereProvider(LLMInterface):
    def __init__(
        self,
        api_key: str,
        default_input_max_characters: int = 1000,
        default_generation_max_output_tokens: int = 1000,
        default_generation_temperature: float = 0.1,
    ):
        self.api_key = api_key
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None

        self.client = cohere.ClientV2(api_key=self.api_key)

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[: self.default_input_max_characters].strip()

    def generate_text(
        self,
        prompt: str,
        chat_history: list | None = None,
        max_output_tokens: int | None = None,
        temperature: float | None = None,
    ):
        if chat_history is None:
            chat_history = []

        if not self.client:
            self.logger.error("Cohere client was not set")
            return None

        if not self.generation_model_id:
            self.logger.error("Generation model for CoHere was not set")
            return None

        max_output_tokens = (
            max_output_tokens
            if max_output_tokens is not None
            else self.default_generation_max_output_tokens
        )
        temperature = (
            temperature
            if temperature is not None
            else self.default_generation_temperature
        )

        messages = list(chat_history)
        messages.append(
            self.construct_prompt(
                prompt=prompt,
                role=CohereEnum.USER.value,
            )
        )

        try:
            response = self.client.chat(
                model=self.generation_model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_output_tokens,
            )
        except Exception as e:
            self.logger.exception("Error while generating text with CoHere: %s", e)
            return None

        if not response:
            self.logger.error("Empty response received from CoHere")
            return None

        text = getattr(
            response, "text", None
        )  # This is instead of writing response.message.content[0].text

        if not text:
            self.logger.error("No text returned by CoHere")
            return None

        return text

    def embed_text(self, text: str, document_type: str | None = None):
        if not self.client:
            self.logger.error("Cohere client was not set")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model for CoHere was not set")
            return None

        input_type = CohereEnum.DOCUMENT.value
        if document_type == DocumentTypeEnum.QUERY:
            input_type = CohereEnum.QUERY.value

        try:
            response = self.client.embed(
                model=self.embedding_model_id,
                texts=[self.process_text(text)],
                input_type=input_type,
                embedding_types=["float"],
            )
        except Exception as e:
            self.logger.exception("Error while embedding text with CoHere: %s", e)
            return None

        if not response or not response.embeddings:
            self.logger.error("Error while embedding text with CoHere")
            return None

        float_embeddings = getattr(response.embeddings, "float", None)
        if not float_embeddings or len(float_embeddings) == 0:
            self.logger.error("No float embeddings returned by CoHere")
            return None

        return float_embeddings[0]

    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self.process_text(prompt),
        }
