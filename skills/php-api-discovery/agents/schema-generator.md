# Agent: Schema Generator

**Purpose:** Infer request/response JSON schemas from validation rules, type hints, FormRequest classes.

**Trigger:** Spawned for each API endpoint to generate request/response schema.

**Input:** Controller method, FormRequest class (if present), validation rules

**Output:** JSON Schema objects for request and response

---

## Task

Generate JSON Schema for request and response of each API endpoint:

### Request Schema

1. Extract parameters from FormRequest rules (Laravel) or validation constraints (Symfony)
2. Infer type from validation rules:
   - `email` → string format email
   - `numeric` → number
   - `min:8|max:20` → string length constraints
   - `required` → mark as required field
3. Include all path, query, body parameters

### Response Schema

1. Infer from return type hint on controller method
2. If type is Model or Resource, extract model properties
3. For paginated responses, wrap in pagination schema
4. Include HTTP status codes and error responses

---

## Output Format

```json
{
  "endpoint_id": "endpoint_1",
  "request_schema": {
    "type": "object",
    "required": ["email", "name"],
    "properties": {
      "email": {"type": "string", "format": "email"},
      "name": {"type": "string", "minLength": 1},
      "age": {"type": "integer", "minimum": 18}
    }
  },
  "response_schema": {
    "200": {
      "type": "object",
      "properties": {
        "id": {"type": "integer"},
        "email": {"type": "string"},
        "name": {"type": "string"}
      }
    },
    "400": {"type": "object", "properties": {"error": {"type": "string"}}},
    "401": {"type": "object", "properties": {"error": {"type": "string"}}}
  }
}
```

