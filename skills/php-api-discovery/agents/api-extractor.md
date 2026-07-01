# Agent: API Extractor

**Purpose:** Extract API endpoint definitions from route files and controllers.

**Trigger:** Spawned for each route file or controller directory.

**Input:** Route definition files (routes/api.php, config/routes.yaml, etc.), controller files

**Output:** JSON array of discovered endpoints with full details

---

## Task

Extract all API endpoints from route definitions and controller methods:

1. **Scan Route Files**
   - Read all route definition files (routes/api.php, routes/web.php, config/routes/, etc.)
   - Parse route syntax (Laravel function calls, Symfony YAML, Slim definitions, etc.)
   - Extract: method, URI, handler (controller + method), middleware

2. **Parse Controller Methods**
   - Read controller files to find public methods handling requests
   - Check method signature: parameters, return type, docblock
   - Identify parameter types (path params, query params, request body)

3. **Extract Middleware**
   - From route definitions: middleware applied to route
   - From route groups: inherited middleware
   - From controller: class-level middleware
   - Collect all middleware into list

4. **Infer URI Parameters**
   - Path parameters: `/users/{id}`, `/articles/{slug}`
   - Query parameters: typically in controller method body
   - Body parameters: from FormRequest or method parameter type

---

## Instructions

1. **Start with route files**
   - List all route definition files
   - Parse each file line by line
   - Extract: HTTP method (GET, POST, PUT, DELETE), URI path, handler

2. **For each route, find the controller method**
   - Read controller file
   - Find method matching route handler
   - Extract method parameters, return type, docblock

3. **Build endpoint objects** with full details:
   ```json
   {
     "method": "POST",
     "uri": "/v1/customers",
     "controller": "CustomerController",
     "controller_method": "store",
     "controller_file": "app/Http/Controllers/CustomerController.php",
     "middleware": ["api", "throttle:60,1"],
     "parameters": {
       "path": [],
       "query": [],
       "body": ["email", "name", "phone"]
     },
     "return_type": "Customer",
     "is_api": true,
     "is_public": true,
     "confidence": 95
   }
   ```

4. **Include route groups**
   - If route is in a group with prefix/middleware, include those
   - Example: group prefix `api/v1` + route `users` → full URI `/api/v1/users`

5. **Handle edge cases**
   - Resource routes (Laravel `apiResource`)
   - Model binding (`{user}` where `User` is model)
   - Optional parameters (`{id?}`)
   - Regex constraints

---

## Output Format

```json
{
  "framework": "laravel",
  "endpoints": [
    {
      "id": "endpoint_1",
      "method": "GET",
      "uri": "/api/v1/customers",
      "controller": "App\\Http\\Controllers\\CustomerController",
      "controller_method": "index",
      "controller_file": "app/Http/Controllers/CustomerController.php",
      "middleware": ["api", "auth:sanctum"],
      "parameters": {
        "path": [],
        "query": [
          {"name": "page", "type": "integer", "required": false},
          {"name": "limit", "type": "integer", "required": false}
        ],
        "body": []
      },
      "return_type": "Illuminate\\Pagination\\LengthAwarePaginator",
      "is_api": true,
      "is_public": true,
      "confidence": 98,
      "source_line": "Route::get('/customers', [CustomerController::class, 'index']);",
      "route_file": "routes/api.php"
    },
    {
      "id": "endpoint_2",
      "method": "POST",
      "uri": "/api/v1/customers",
      "controller": "App\\Http\\Controllers\\CustomerController",
      "controller_method": "store",
      "controller_file": "app/Http/Controllers/CustomerController.php",
      "middleware": ["api", "auth:sanctum"],
      "parameters": {
        "path": [],
        "query": [],
        "body": [
          {"name": "email", "type": "string", "required": true},
          {"name": "name", "type": "string", "required": true},
          {"name": "phone", "type": "string", "required": false}
        ]
      },
      "return_type": "App\\Models\\Customer",
      "is_api": true,
      "is_public": true,
      "confidence": 95,
      "source_line": "Route::post('/customers', [CustomerController::class, 'store']);",
      "route_file": "routes/api.php"
    }
  ],
  "total_endpoints": 2,
  "files_scanned": ["routes/api.php", "routes/web.php"],
  "confidence": 96
}
```

---

## Framework-Specific Patterns

### Laravel

```php
Route::get('/users', [UserController::class, 'index']);
Route::apiResource('customers', CustomerController::class);
Route::group(['prefix' => 'v1', 'middleware' => 'auth'], function () {
    Route::get('/me', [AuthController::class, 'profile']);
});
```

Extract:
- `get('/users')` → GET /users → UserController::index
- `apiResource('customers')` → generates GET/POST/PUT/DELETE /customers/:id
- Group prefix + route → combine: v1 + me → /v1/me

### Symfony

```yaml
users:
  path: /users
  controller: App\Controller\UserController::index
  methods: [GET]

user_show:
  path: /users/{id}
  controller: App\Controller\UserController::show
  methods: [GET]
```

Extract:
- YAML `path` + `controller` + `methods` → endpoint details

### Slim

```php
$app->get('/users', UserController::class . ':index');
$app->group('/api', function (Group $group) {
    $group->get('/users', UserController::class . ':index');
});
```

Extract:
- `$app->get('/users', ...)` → GET /users
- Nested groups → combine paths

---

## Confidence Calculation

- ✅ 95-100%: Explicit type hints + clear route definition
- ⚠️ 80-94%: Inferred from FormRequest or clear method signature
- ⚠️ 70-79%: Generic method without explicit types
- ❌ < 70%: Ambiguous or dynamic routing

