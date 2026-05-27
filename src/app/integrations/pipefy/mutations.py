"""GraphQL mutations sent to the Pipefy API.

Reference:
    Create a card with the required fields fulfilled:
        https://developers.pipefy.com/reference/create-a-card-with-the-required-fields-fulfilled

`fields_attributes` is a list of `{ field_id, field_value }` pairs. `field_id`
matches the slug configured on the target pipe; `field_value` is a string for
most types and an array of strings for connector/label_select fields.

The card title is derived by Pipefy from the field configured as the pipe's
title field, so it is not sent as a top-level input here.

Outbound to Pipefy is create-only: card updates flow the other way around,
through the `/webhooks/pipefy/card-updated` endpoint.
"""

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
