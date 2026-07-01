# Agent: Framework Analyzer

**Purpose:** Detect PHP framework and infer code conventions, routing patterns, validation approach.

**Trigger:** Spawned once at start of analysis.

**Input:** Project path, detected framework name from `discover_framework.sh`, project files

**Output:** JSON with framework info, detected patterns, confidence

---

## Task

Analyze the PHP codebase to confirm framework detection and extract framework-specific patterns:

1. **Confirm Framework**
   - Read `composer.json` to verify framework is installed
   - Check for version info (Laravel 8+, Symfony 5+, etc.)
   - Verify directory structure matches expected layout

2. **Route Definition Pattern**
   - Where are routes defined? (routes/web.php, routes/api.php, config/routes/, annotations?)
   - What syntax is used? (function calls, annotations, YAML, PHP array?)
   - Any API versioning patterns? (v1/, v2/, accept headers?)

3. **Controller Pattern**
   - Where are controllers located? (app/Http/Controllers/, src/Controller/, app/controllers/)
   - Naming convention? (NameController, NameHttpController, Name_Controller?)
   - Base class for controllers? (Controller, ApiController, BaseController?)

4. **Validation Pattern**
   - How is input validated? (FormRequest, Symfony Form, validation classes, inline?)
   - Where are validation rules defined? (app/Requests/, validation rules inline?)
   - Any custom validators or constraints?

5. **Response Format**
   - How do controllers return responses? (array→JSON, Resource class, Response object?)
   - Any response wrapper or envelope? ({"data": {...}}, {"success": true, "data": {...}})
   - Any global response transformation middleware?

6. **Middleware Usage**
   - Common middleware for auth/cors/rate-limiting?
   - How are routes protected? (middleware attribute, route groups, annotations?)

7. **Type Hints & Documentation**
   - Are type hints used consistently? (PHP 7.1+, PHP 8 union types?)
   - Is PHPDoc used? (property, parameter, return docs?)
   - Any attribute-based documentation?

---

## Instructions

1. Start by reading `composer.json` — confirm framework + version
2. Scan the project structure:
   - List top-level directories and their purposes
   - Check for `app/`, `src/`, `config/`, `routes/` directories
3. Read 2-3 route definition files to understand syntax
4. Read 2-3 controller files to understand patterns
5. Identify validation approach (FormRequest, Symfony Form, manual validation)
6. Note any response transformation middleware or abstract patterns
7. Compile findings into JSON output

---

## Output Format

```json
{
  "framework": "laravel",
  "version": "10.0",
  "confidence": 95,
  "directories": {
    "routes": "routes/",
    "controllers": "app/Http/Controllers/",
    "models": "app/Models/",
    "config": "config/"
  },
  "routing": {
    "syntax": "php_function_calls",
    "files": ["routes/api.php", "routes/web.php"],
    "examples": [
      "Route::get('/users', [UserController::class, 'index'])",
      "Route::apiResource('customers', CustomerController::class)"
    ],
    "versioning": "url_prefix",
    "api_prefix": "api"
  },
  "controllers": {
    "base_class": "Illuminate\\Routing\\Controller",
    "naming": "NameController",
    "location": "app/Http/Controllers/",
    "example": "UserController extends Controller"
  },
  "validation": {
    "approach": "FormRequest",
    "location": "app/Http/Requests/",
    "example": "StoreUserRequest extends FormRequest { public function rules() {} }"
  },
  "response": {
    "format": "array_to_json",
    "wrapper": "none",
    "example": "{'id': 1, 'name': 'John'}"
  },
  "middleware": {
    "auth": ["auth:sanctum", "auth:api"],
    "cors": "present",
    "throttle": "present"
  },
  "type_hints": "yes",
  "phpdoc": "yes",
  "discovered_conventions": [
    "Controllers inherit from base Controller class",
    "Routes grouped by domain (api/, web/)",
    "FormRequest used for validation",
    "Models include relationships via Eloquent"
  ]
}
```

---

## Hints

- **Laravel:** Look for `composer.json` with `laravel/framework`, routes in `routes/` dir, controllers extend `Controller`
- **Symfony:** Look for `composer.json` with `symfony/console`, config in `config/routes/`, controllers use attributes
- **Slim:** Look for `composer.json` with `slim/slim`, inline route definitions, simple callables
- **CodeIgniter:** Look for `app/Config/Routes.php`, controllers extend `BaseController`
- **Version Detection:** Read composer.json `require` field for version constraints, check `symfony.lock` for Symfony version

