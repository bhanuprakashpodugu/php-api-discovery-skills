# Confidence Scoring System

Findings are scored 0-100 based on evidence strength. This helps you prioritize manual review of uncertain inferences.

---

## Score Bands

| Score | Category | Interpretation | Action |
|-------|----------|-----------------|--------|
| 90-100% | High Confidence | Explicit evidence (type hints, clear patterns) | ✅ Include in output as-is |
| 80-89% | Good Confidence | Well-supported inference (docblocks, convention) | ✅ Include, monitor |
| 75-79% | Medium Confidence | Reasonable inference from context | ⚠️ Flag for review |
| 50-74% | Low Confidence | Heuristic-based classification | ⚠️ Flag, mark uncertain |
| < 50% | Very Low Confidence | Guessed from naming patterns | ❌ Mark uncertain, may exclude |

---

## Domain Classification Scoring

How confidence is calculated for assigning APIs to business domains:

### High Confidence (90-100%)

- ✅ Controller name explicitly indicates domain
  - `CustomerController` → Customer (+20%)
  - `AuthenticationController` → Auth (+20%)
  - `PasswordResetController` → Password (+20%)
- ✅ Route path starts with domain keyword
  - `/customers/` → Customer (+15%)
  - `/auth/` → Auth (+15%)
  - `/password/` → Password (+15%)
- ✅ Middleware indicates restriction
  - Middleware: `admin` → Admin domain (+20%)
  - Middleware: `auth` on auth routes → Auth domain (+10%)

**Calculation:** Base 50% + indicators

Example: `CustomerController` with route `/customers/` + no special middleware = 50 + 20 + 15 = **85% confidence**

### Medium Confidence (75-89%)

- ⚠️ Method name suggests domain but not explicit
  - `forgotPassword()` → Password (+10%)
  - `getProfile()` → Customer (+10%)
- ⚠️ Request/response fields indicate domain
  - Request has `email` + `password` → Auth (+8%)
  - Response has `customer_id`, `preferences` → Customer (+8%)
- ⚠️ Generic controller with domain-specific methods
  - `ApiController` with methods `loginUser()`, `registerUser()` → Auth (+12%)

### Low Confidence (50-74%)

- ❌ Only generic naming available
  - `Controller` class with no clear name → Generic (-20%)
  - Method `handle()` or `process()` → Unknown purpose (+5%)
- ❌ Multiple possible domains (ambiguous)
  - Could be Payment or Admin based on available evidence (-15%)
- ❌ No clear indicators
  - Generic CRUD routes without context → Generic (+20%)

### Very Low Confidence (< 50%)

- ❌ No evidence available
- ❌ Contradictory signals
- **Action:** Mark as uncertain, exclude from OpenAPI, flag in dashboard

---

## Schema Inference Scoring

How confidence is calculated for request/response schema extraction:

### High Confidence (90-100%)

- ✅ Type hints present on all parameters
  - `public function store(StoreUserRequest $request)` → +25%
- ✅ FormRequest class with explicit rules
  - Laravel `StoreUserRequest` with `rules()` → +20%
- ✅ Return type hint on method
  - `public function show(int $id): User` → +20%

**Calculation:** Base 50% + indicators = 95%

### Medium Confidence (75-89%)

- ⚠️ Partial type hints
  - Some parameters typed, others not → +10%
- ⚠️ PHPDoc annotations present
  - `@param string $email` → +12%
  - `@return json` → +10%
- ⚠️ Inferred from validation rules
  - Laravel rule `email` → field type `string` → +8%
  - Rule `numeric` → field type `number` → +8%

### Low Confidence (50-74%)

- ❌ No type hints or documentation
  - Generic `$request` parameter → +5%
  - Unknown return type → +5%
- ❌ Inferred from naming convention alone
  - Parameter `$userId` → likely integer (+5%)
  - Field `$email` → likely string (+3%)

### Very Low Confidence (< 50%)

- ❌ No indicators available
- ❌ Generic types (`mixed`, `array`, `stdClass`)
- **Action:** Mark with `x-confidence: "very_low"` or exclude

---

## Framework-Specific Patterns

Boost confidence based on framework patterns:

### Laravel FormRequest (+15%)

```php
class StoreUserRequest extends FormRequest {
    public function rules() {
        return [
            'email' => 'required|email',
            'password' => 'required|min:8'
        ];
    }
}
```

Presence of FormRequest strongly indicates request schema. **Boost: +15%**

### Symfony Constraints (+12%)

```php
#[Assert\Email]
#[Assert\NotBlank]
private $email;
```

Symfony attribute constraints indicate field type. **Boost: +12%**

### PHPStan Type Analysis (+20%)

If `run_phpstan: true`, PHPStan inferred types override heuristics:

```json
{
  "inferred_types": {
    "Customer": {
      "properties": {
        "email": "string",
        "age": "int|null"
      }
    }
  }
}
```

**Boost: +20%** (PHPStan is highly reliable)

---

## Business Rule Extraction Scoring

How confidence is calculated for validation rules, feature flags, authorization:

### High Confidence (90-100%)

- ✅ Explicit code patterns
  - `if (featureEnabled('new_checkout'))` → Feature flag (+25%)
  - Middleware: `can:admin` → Authorization rule (+25%)
  - Validation rule: `required|email` → Business rule (+20%)

### Medium Confidence (75-89%)

- ⚠️ Inferred from method names
  - `isEligibleForCheckout()` → Business rule (+10%)
  - `canUserDelete()` → Authorization rule (+12%)
- ⚠️ Config-based rules
  - `config('auth.password_min_length')` → Policy (+8%)

### Low Confidence (50-74%)

- ❌ Generic validation without context
  - `min:8` without field name → +5%
- ❌ Comment-based documentation
  - `// Check if admin` → +3%

---

## Flagged Items Dashboard

Items flagged for manual review:

- All findings with confidence < 80% marked `⚠️ Low Confidence`
- HTML dashboard shows:
  - Confidence score per finding
  - Evidence list (why this score)
  - Recommended action
  - Option to override/correct

---

## Confidence Calculation Example

### Example 1: Clear Laravel API

```php
// app/Http/Controllers/CustomerController.php
class CustomerController extends Controller {
    public function store(StoreCustomerRequest $request): Customer {
        return Customer::create($request->validated());
    }
}

// routes/api.php
Route::post('/customers', [CustomerController::class, 'store']);
```

**Domain Classification:**
- Controller name `CustomerController` → +20%
- Route `/customers` → +15%
- Base → +50%
- **Total: 85%** (Good Confidence ✅)

**Schema Inference:**
- FormRequest `StoreCustomerRequest` → +15%
- Return type `Customer` → +20%
- Base → +50%
- **Total: 85%** (Good Confidence ✅)

### Example 2: Generic PHP without Type Hints

```php
// Generic controller
class ApiController {
    public function handle($request) {
        // Parse $request
        // Unknown response type
    }
}
```

**Domain Classification:**
- Controller name `ApiController` (generic) → +10%
- No route prefix → +5%
- No middleware hints → +0%
- Base → +50%
- **Total: 65%** (Low Confidence ⚠️)

**Schema Inference:**
- No type hints → +0%
- No return type → +0%
- No FormRequest → +0%
- Base → +50%
- **Total: 50%** (Very Low Confidence ⚠️)

---

## Configuration

Set `min_confidence` in `php-api-discovery.config.json` to control threshold:

```json
{
  "min_confidence": 80
}
```

Only findings ≥ 80% included in main reports. Below threshold marked as uncertain in dashboard.

