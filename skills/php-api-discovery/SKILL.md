---
name: php-api-discovery
description: Discover and document REST APIs in PHP codebases. Automatically scan controllers, routes, and models across Laravel, Symfony, Slim, and other frameworks to generate comprehensive OpenAPI specifications, JSON schemas, and business-level API catalogs. Use when the user wants to reverse-engineer PHP applications into documentation, analyze API structure, generate Swagger specs from PHP code, or create API inventories for modernization projects. Triggers on "document my PHP APIs", "generate OpenAPI from PHP", "analyze Laravel routes", "discover Symfony endpoints", "PHP API catalog", "reverse engineer PHP app", "map PHP APIs to database".
compatibility: Docker (PHPStan, Psalm), Git, Python 3.8+
---

# PHP API Discovery & Documentation

This skill discovers and documents REST APIs in PHP codebases across all major frameworks. It generates OpenAPI 3.1 specifications, JSON schemas, business-level API catalogs, and dependency mappings — all without requiring local PHP installation.

## What It Does

The skill executes a 20-phase analysis pipeline that:

1. **Discovers** all REST API endpoints from controllers and route definitions
2. **Classifies** APIs into business domains (Customer, Content, Auth, Configuration, etc.)
3. **Extracts** request/response schemas from validation rules and type hints
4. **Identifies** business rules, feature flags, and authorization policies
5. **Maps** API dependencies to services, models, and databases
6. **Generates** OpenAPI 3.1 specifications with JSON schemas and examples
7. **Flags** uncertain inferences with confidence scores (0-100%)
8. **Reports** API ownership (git blame), recent changes, and metadata

## How to Use

### Basic Usage

Run the skill with a path to a PHP project:

```bash
/php-api-discovery --path /path/to/laravel-app
```

This triggers automatic analysis. The skill:
- Detects the framework (Laravel, Symfony, Slim, etc.)
- Scans all routes, controllers, and models
- Generates OpenAPI + JSON schemas + business report
- Saves artifacts to `output/` directory

### Configuration Overrides

Create a `php-api-discovery.config.json` file in your project root to customize behavior:

```json
{
  "framework": "laravel",
  "domains": {
    "CustomerController": "Customer",
    "ArticleController": "Content"
  },
  "additional_apis": [
    {"method": "GET", "uri": "/internal/health", "description": "Health check"}
  ],
  "min_confidence": 75,
  "include_git_metadata": true,
  "run_phpstan": true
}
```

See `references/config-schema.md` for full schema.

## Workflow

The skill follows a **hybrid workflow**: automated by default, config-file overrides available, no interactive prompts (CI/CD friendly).

### Phase 1-2: Discovery
- Scan PHP files for controllers, routes, models, configuration
- Extract all endpoints: method, URI, controller, middleware

### Phase 3-12: Domain Classification
- Classify endpoints by business domain using taxonomy (see `references/domain-classification.md`)
- Examples: Customer APIs, Content APIs, Authentication APIs, Feature Flags
- Confidence scoring: flag uncertain classifications

### Phase 13-14: Schema Extraction
- Extract request schemas from Laravel validation rules, Symfony constraints, PHP type hints
- Extract response schemas from return types, PHPDoc annotations
- Use PHPStan for advanced type inference (if `run_phpstan: true`)

### Phase 15: Business Rules
- Identify validation rules, authorization policies, feature flags
- Map feature flags to affected APIs

### Phase 16-18: Dependency Mapping
- Build API → Controller → Service → Repository → Model chain
- Map models to database tables and columns
- Generate dependency graph JSON

### Phase 19: OpenAPI Generation
- Aggregate all data into OpenAPI 3.1 specification
- Include confidence scores in `x-confidence` extension field
- Include API ownership in `x-git-owner` extension field (if git metadata enabled)
- Add examples, error codes, security definitions

### Phase 20: Report Generation
- Create HTML dashboard with:
  - Confidence distribution chart
  - Flagged items (low-confidence findings)
  - API inventory by domain
  - Coverage metrics

## Output Artifacts

All outputs saved to `output/` directory:

| Artifact | Purpose |
|----------|---------|
| `api-inventory.json` | All discovered endpoints with confidence scores |
| `domain-catalog/` | APIs grouped by business domain |
| `openapi.yaml` | OpenAPI 3.1 specification with schemas + examples |
| `openapi-validation.txt` | Postman CLI validation results (if available) |
| `business-rules.md` | Validation rules, feature flags, policies |
| `dependency-graph.json` | API → Service → Repository → Model chain |
| `database-mapping.md` | Tables/columns accessed by each API |
| `security-report.md` | Authentication/authorization mechanisms |
| `git-metadata.json` | API owners (from git blame), recent changes |
| `phpstan-report.json` | Type analysis results (if `run_phpstan: true`) |
| `coverage-dashboard.html` | Interactive report with metrics + flagged items |

## Confidence Scoring

Each finding is scored 0-100%:

| Score | Meaning |
|-------|---------|
| 90-100% | High confidence: explicit type hints, clear patterns |
| 75-89% | Medium confidence: inferred from docblocks or convention |
| 50-74% | Low confidence: heuristic-based classification |
| < 50% | Very low confidence: guessed from naming patterns |

Findings < 80% are marked `⚠️ Low Confidence` in reports and included in the flagged items dashboard for manual review. See `references/confidence-scoring.md` for details.

## Framework Support

The skill automatically detects these PHP frameworks:

- **Laravel** — routes/web.php, routes/api.php, route attributes, FormRequest validation
- **Symfony** — config/routes/, attribute-based routing, Symfony Form types
- **Slim** — route definitions, route parameters
- **Lumen** — routes/web.php, Lumen-specific conventions
- **CodeIgniter** — app/Config/Routes.php, Controllers
- **Yii** — config/web.php routes, Yii controllers
- **Zend** — module config/routes
- **CakePHP** — config/routes.php, route attributes

If framework undetected, falls back to generic PHP analysis.

## External Tools

The skill optionally runs external analysis tools via Docker:

- **PHPStan** — Advanced type checking and inference (optional, `run_phpstan: true`)
- **Postman CLI** — OpenAPI 3.1 specification validation (optional, if installed)
- **Git** — API ownership and change history (optional, `include_git_metadata: true`)

No local PHP/Composer installation required. See `references/docker-tools.md` for setup.

## Advanced: Domain Taxonomy

Business domain classification uses a standard taxonomy. See `references/domain-classification.md` for:

- Customer/User APIs (profile, auth, preferences)
- Content APIs (CMS, banners, articles, FAQs)
- Terms & Conditions APIs (legal, privacy, consent)
- Authentication APIs (login, logout, token refresh)
- Authorization APIs (roles, permissions, policies)
- Password APIs (forgot password, reset, change)
- Email APIs (verification, preferences, newsletters)
- Configuration APIs (feature flags, environment variables)
- Payment/Cart APIs (checkout, orders, cart)
- Notification APIs (alerts, messages)

Override classifications in `php-api-discovery.config.json`:

```json
{
  "domains": {
    "CustomApiController": "Configuration",
    "PaymentController": "Payment"
  }
}
```

## Limitations

- **Runtime behavior**: Cannot analyze dynamic routes or reflection-based APIs
- **Incomplete type hints**: Falls back to PHPDoc or heuristics when type hints missing
- **External APIs**: Cannot analyze API calls to external systems (only internal APIs)
- **Framework variants**: May not recognize custom routing or non-standard conventions

All uncertain inferences marked with confidence scores in output.

## References

- `frameworks.md` — Framework-specific patterns and route syntax
- `domain-classification.md` — Business domain taxonomy with keywords
- `config-schema.md` — Configuration file JSON schema
- `confidence-scoring.md` — How confidence scores are calculated
- `docker-tools.md` — External tool setup (PHPStan, Postman CLI)
- `openapi-template.md` — OpenAPI 3.1 structure and examples

---

**Next steps:** Run `/php-api-discovery --path <your-project>` to begin analysis. Monitor `output/coverage-dashboard.html` for results and flagged items.
