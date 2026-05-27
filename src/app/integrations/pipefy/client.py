"""Pipefy GraphQL client — BOILERPLATE.

The HTTP layer is stubbed: `create_card` builds the `query` + `variables`
exactly as they would be sent to the official endpoint
(`https://api.pipefy.com/graphql`) and returns a simulated payload.

Updates to the card come from Pipefy via the `/webhooks/pipefy/card-updated`
endpoint, so this client only handles outbound card creation.

TODO (real integration):
    1. Replace `_simulate` with an `httpx.AsyncClient.post(...)` call carrying
       `Authorization: Bearer <PIPEFY_TOKEN>`.
    2. Map the real `field_id` slugs from the target pipe.
    3. Handle the GraphQL response `errors[]` array.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.integrations.pipefy.mutations import CREATE_CARD_MUTATION


@dataclass(frozen=True)
class PipefySettings:
    api_url: str = "https://api.pipefy.com/graphql"
    api_token: str = ""  # TODO: load from Settings/env
    pipe_id: str = ""  # TODO: target pipe ID
    # field_ids must match the slugs configured on the Pipefy pipe
    field_cliente_nome: str = "cliente_nome"
    field_cliente_email: str = "cliente_email"
    field_valor_patrimonio: str = "valor_patrimonio"


class PipefyClient:
    """GraphQL client. Currently only assembles the payload — real `httpx` is TODO."""

    def __init__(self, settings: PipefySettings | None = None) -> None:
        self.settings = settings or PipefySettings()

    async def create_card(
        self,
        *,
        cliente_nome: str,
        cliente_email: str,
        valor_patrimonio: Decimal,
    ) -> dict[str, Any]:
        variables = {
            "pipeId": self.settings.pipe_id,
            "fields": [
                {"field_id": self.settings.field_cliente_nome, "field_value": cliente_nome},
                {"field_id": self.settings.field_cliente_email, "field_value": cliente_email},
                {
                    "field_id": self.settings.field_valor_patrimonio,
                    "field_value": str(valor_patrimonio),
                },
            ],
        }
        return await self._simulate(
            CREATE_CARD_MUTATION,
            variables,
            stub_response={"data": {"createCard": {"card": {"id": "stub-card-id"}}}},
        )

    async def _simulate(
        self,
        query: str,
        variables: dict[str, Any],
        *,
        stub_response: dict[str, Any],
    ) -> dict[str, Any]:
        """TODO: replace with a real HTTP call to the Pipefy endpoint.

        Real implementation example:

            async with httpx.AsyncClient() as http:
                resp = await http.post(
                    self.settings.api_url,
                    headers={"Authorization": f"Bearer {self.settings.api_token}"},
                    json={"query": query, "variables": variables},
                )
                resp.raise_for_status()
                return resp.json()
        """
        _ = (query, variables)  # only consumed by the simulated payload
        return stub_response
