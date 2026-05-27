CREATE_CARD_MUTATION = """
mutation CreateCard($pipeId: ID!, $fields: [FieldValueInput!]!) {
  createCard(input: {
    pipe_id: $pipeId,
    fields_attributes: $fields
  }) {
    card {
      id
      title
    }
  }
}
""".strip()
