from httpx import AsyncClient

from app.domains.clientes.models import STATUS_AGUARDANDO


async def test_graphql_health_query(client: AsyncClient) -> None:
    response = await client.post(
        "/graphql",
        json={"query": "{ health }"},
    )
    assert response.status_code == 200
    assert response.json() == {"data": {"health": "ok"}}


async def test_graphql_criar_cliente_mutation(client: AsyncClient) -> None:
    mutation = """
    mutation CriarCliente($dados: ClienteCreateInput!) {
      criarCliente(dados: $dados) {
        id
        nome
        email
        status
        prioridade
        pipefyCardId
      }
    }
    """
    variables = {
        "dados": {
            "clienteNome": "Ana Pereira",
            "clienteEmail": "ana.pereira@example.com",
            "tipoSolicitacao": "Atualização cadastral",
            "valorPatrimonio": "180000",
        }
    }

    response = await client.post(
        "/graphql",
        json={"query": mutation, "variables": variables},
    )

    assert response.status_code == 200
    body = response.json()
    assert "errors" not in body, body
    cliente = body["data"]["criarCliente"]
    assert cliente["email"] == "ana.pereira@example.com"
    assert cliente["nome"] == "Ana Pereira"
    assert cliente["status"] == STATUS_AGUARDANDO
    assert cliente["prioridade"] is None
    assert cliente["pipefyCardId"] == "stub-card-id"


async def test_graphql_cliente_por_email_query(client: AsyncClient) -> None:
    await client.post(
        "/clientes",
        json={
            "cliente_nome": "Bruno Costa",
            "cliente_email": "bruno.costa@example.com",
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": 50000,
        },
    )

    query = """
    query ($email: String!) {
      clientePorEmail(email: $email) {
        nome
        email
        valorPatrimonio
        status
      }
    }
    """
    response = await client.post(
        "/graphql",
        json={"query": query, "variables": {"email": "bruno.costa@example.com"}},
    )

    assert response.status_code == 200
    body = response.json()
    assert "errors" not in body, body
    cliente = body["data"]["clientePorEmail"]
    assert cliente == {
        "nome": "Bruno Costa",
        "email": "bruno.costa@example.com",
        "valorPatrimonio": "50000.00",
        "status": STATUS_AGUARDANDO,
    }
