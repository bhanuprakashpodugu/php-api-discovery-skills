# PHP Framework Patterns Reference

This document describes route/controller patterns for each supported PHP framework. Use this to extract API endpoints and classify by domain.

## Laravel

**Route Files:** `routes/web.php`, `routes/api.php`, `routes/console.php`

**Route Definition Syntax:**

```php
// Basic routes
Route::get('/users', [UserController::class, 'index']);
Route::post('/users', [UserController::class, 'store']);
Route::put('/users/{id}', [UserController::class, 'update']);
Route::delete('/users/{id}', [UserController::class, 'destroy']);

// Route groups with prefix/middleware
Route::prefix('v1')->middleware('auth:sanctum')->group(function () {
    Route::get('/me', [AuthController::class, 'profile']);
});

// Attribute routing (Laravel 8+)
#[Route('GET', '/posts')]
public function listPosts() {}

// API routes (auto-prefixed /api/)
Route::apiResource('customers', CustomerController::class);
```

**Controller Location:** `app/Http/Controllers/` and subdirectories

**Request Validation:** `app/Http/Requests/` FormRequest classes

```php
class StoreUserRequest extends FormRequest {
    public function rules() {
        return ['email' => 'required|email', 'password' => 'required|min:8'];
    }
}
```

**Response Format:** Controller method returns response (Array → JSON, Resource class, or Model)

---

## Symfony

**Route Definition Files:** `config/routes/` (YAML/XML) or attributes in controllers

**Route Syntax (YAML):**

```yaml
users_list:
  path: /users
  controller: App\Controller\UserController::list
  methods: [GET]

users_create:
  path: /users
  controller: App\Controller\UserController::create
  methods: [POST]
```

**Attribute Routing (Symfony 5.2+):**

```php
class UserController {
    #[Route('/users', name: 'users_list', methods: ['GET'])]
    public function list() {}

    #[Route('/users/{id}', name: 'user_show', methods: ['GET'])]
    public function show($id) {}
}
```

**Controller Location:** `src/Controller/`

**Validation:** Symfony Form types or validation constraints

```php
#[Assert\Email]
#[Assert\NotBlank]
private $email;
```

**Response Format:** JsonResponse or serialized objects

---

## Slim

**Route Definition:** Main `index.php` or route collection

```php
$app->get('/users', UserController::class . ':list');
$app->post('/users', UserController::class . ':create');
$app->get('/users/{id}', UserController::class . ':show');

// Route groups
$app->group('/api', function (Group $group) {
    $group->get('/users', UserController::class . ':list');
})->add($authMiddleware);
```

**Controller Location:** `src/` or `app/`

**Middleware:** Added via `->add()` or `->middleware()`

**Response Format:** ResponseInterface (typically JSON)

---

## Lumen

**Route Definition:** `routes/web.php`

Similar to Laravel but lightweight:

```php
$router->get('/users', 'UserController@index');
$router->post('/users', 'UserController@store');
$router->group(['prefix' => 'v1', 'middleware' => 'auth'], function () use ($router) {
    $router->get('/me', 'AuthController@profile');
});
```

**Controller Location:** `app/Http/Controllers/`

---

## CodeIgniter 4

**Route Definition:** `app/Config/Routes.php`

```php
$routes->get('/users', 'UserController::index');
$routes->post('/users', 'UserController::create');
$routes->resource('customers', ['controller' => 'CustomerController']);

// Route groups
$routes->group('api', ['namespace' => 'App\Controllers\Api'], function ($routes) {
    $routes->get('users', 'UserController::list');
});
```

**Controller Location:** `app/Controllers/` or `app/Controllers/Api/`

**Validation:** `app/Validation/` custom rules

---

## Yii 2

**Route Definition:** `config/web.php`

```php
'urlManager' => [
    'rules' => [
        'GET users' => 'user/list',
        'POST users' => 'user/create',
        'GET users/<id>' => 'user/show',
        'class' => 'yii\web\UrlManager',
    ]
]
```

**RESTful Routes:**

```php
'urlManager' => [
    'class' => 'yii\rest\UrlManager',
    'enablePrettyUrl' => true,
    'rules' => [
        'POST users' => 'user/create',
        'GET users' => 'user/index',
    ]
]
```

**Controller Location:** `app/controllers/` or `app/` (with namespace)

---

## CakePHP

**Route Definition:** `config/routes.php`

```php
Router::connect('/', ['controller' => 'Pages', 'action' => 'display', 'home']);
Router::scope('/api', ['prefix' => 'Api'], function (RouteBuilder $routes) {
    $routes->setRouteClass(DashedRoute::class);
    $routes->resources('Users');
    $routes->get('/me', ['controller' => 'Auth', 'action' => 'profile']);
});
```

**RESTful:** `Router::mapResources()` generates standard CRUD routes

**Controller Location:** `src/Controller/`

---

## Zend/Laminas

**Route Definition:** `config/routes.php` or `config/module.config.php`

```php
'router' => [
    'routes' => [
        'users' => [
            'type' => Literal::class,
            'options' => [
                'route' => '/users',
                'defaults' => ['controller' => UserController::class, 'action' => 'index'],
            ],
        ],
        'api' => [
            'type' => Segment::class,
            'options' => [
                'route' => '/api/v1/:resource/:id',
                'constraints' => ['resource' => '[a-z]+', 'id' => '[0-9]+'],
            ],
        ],
    ],
],
```

**Controller Location:** `src/Controller/` (module-based)

---

## Generic PHP

For unrecognized frameworks, search for:

1. URL routing patterns in configuration files (*.php, *.json, *.yaml)
2. Request handler functions (`function handle($request)`, `class Handler`)
3. HTTP method patterns (`GET`, `POST`, `PUT`, `DELETE`)
4. Controller class definitions inheriting from base class

---

## Common Patterns Across Frameworks

### Controller Methods

Standard CRUD methods:

- `index()` / `list()` → GET collection
- `show($id)` / `get($id)` → GET single resource
- `create()` / `store()` → POST create
- `edit($id)` / `update($id)` → PUT/PATCH update
- `destroy($id)` / `delete($id)` → DELETE resource

Custom action methods:
- `login()`, `logout()`, `profile()` → Auth-related
- `search()`, `filter()` → Query operations
- `export()`, `import()` → Data operations

### Parameter Extraction

**Path parameters:**
- Laravel/Symfony: `{id}` or `{uuid}`
- Slim/Lumen: `{id}`
- CodeIgniter: `{id}`

**Query parameters:** `?page=1&limit=10` (framework-agnostic)

**Request body:** POST/PUT request content (application/json, form-data)

### Middleware Patterns

Indicate route security/authorization:

- `auth` / `authenticated` → Requires authentication
- `guest` → Unauthenticated only
- `admin` / `isAdmin` → Admin-only
- `api` / `api-auth` → API authentication
- `cors` → Cross-origin allowed
- `throttle` / `rate-limit` → Rate limited

### Response Status Codes

Standard HTTP responses across frameworks:

- `200` → Success (GET, PUT, PATCH)
- `201` → Created (POST)
- `204` → No Content (DELETE success)
- `400` → Bad Request (validation error)
- `401` → Unauthorized (auth required)
- `403` → Forbidden (insufficient permissions)
- `404` → Not Found
- `409` → Conflict
- `422` → Unprocessable Entity (validation)
- `500` → Server Error

