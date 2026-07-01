# PHP API Discovery Skills

Reverse-engineer REST APIs from PHP codebases into comprehensive OpenAPI specifications, JSON schemas, and business-level API catalogs.

## Features

- **Framework Detection** — Auto-detect Laravel, Symfony, Slim, Lumen, CodeIgniter, Yii, Zend, CakePHP
- **API Endpoint Discovery** — Extract all REST APIs from routes and controllers
- **Business Domain Classification** — Classify APIs into domains (Customer, Content, Auth, Payment, etc.)
- **Schema Extraction** — Infer request/response JSON schemas from validation rules and type hints
- **OpenAPI 3.1 Generation** — Generate Swagger specs with examples and security definitions
- **Confidence Scoring** — Flag uncertain inferences (0-100% confidence)
- **Git Metadata** — Track API ownership via git blame
- **HTML Dashboard** — Interactive reports with coverage metrics and flagged items
- **Config Overrides** — Customize via `php-api-discovery.config.json`

## Installation

```bash
npx skills add https://github.com/bhanuprakashpodugu/php-api-discovery-skills --skill php-api-discovery
```

## Usage

### Basic Analysis

```bash
/php-api-discovery --path /path/to/laravel-app
```

Outputs:
- `output/openapi.yaml` — OpenAPI 3.1 specification
- `output/api-inventory.json` — All discovered endpoints
- `output/domain-catalog/` — APIs grouped by domain
- `output/business-rules.md` — Validation rules and policies
- `output/coverage-dashboard.html` — Interactive report

### Configuration

Create `php-api-discovery.config.json` in your project root:

```json
{
  "framework": "laravel",
  "domains": {
    "CustomerController": "Customer",
    "ArticleController": "Content"
  },
  "additional_apis": [
    {"method": "GET", "uri": "/health", "domain": "Internal"}
  ],
  "min_confidence": 75,
  "include_git_metadata": true,
  "run_phpstan": false
}
```

See `skills/php-api-discovery/references/config-schema.md` for full schema.

## Supported Frameworks

- **Laravel** — routes/api.php, FormRequest validation, Eloquent models
- **Symfony** — config/routes/, Symfony Form types, Doctrine ORM
- **Slim** — route definitions, middleware, callables
- **Lumen** — routes/web.php, lightweight Laravel
- **CodeIgniter 4** — app/Config/Routes.php, models
- **Yii 2** — config/web.php routes, Yii models
- **Zend/Laminas** — config/module.config.php, module structure
- **CakePHP** — config/routes.php, CakePHP conventions
- **Generic PHP** — fallback for unknown frameworks

## Output Artifacts

| File | Purpose |
|------|---------|
| `api-inventory.json` | All discovered endpoints with confidence scores |
| `domain-catalog/` | APIs grouped by business domain |
| `openapi.yaml` | OpenAPI 3.1 specification with schemas + examples |
| `business-rules.md` | Validation rules, feature flags, policies |
| `dependency-graph.json` | API → Service → Model → DB mappings |
| `database-mapping.md` | Tables and columns accessed by each API |
| `security-report.md` | Auth/authz mechanisms and sensitive data |
| `git-metadata.json` | API owners, recent changes, commit history |
| `coverage-dashboard.html` | Interactive report with metrics + flagged items |

## Confidence Scoring

Each finding scored 0-100%:

- **90-100%** — High confidence: explicit type hints, clear patterns
- **75-89%** — Good confidence: inferred from docblocks/conventions
- **50-74%** — Low confidence: heuristic-based classification
- **< 50%** — Very low confidence: marked uncertain in output

Findings < 80% flagged in dashboard for manual review.

## 20-Phase Analysis

1-2. **Discovery** — Scan codebase, extract endpoints  
3-12. **Domain Classification** — Classify APIs by business domain  
13-14. **Schema Extraction** — Infer request/response types  
15. **Business Rules** — Extract validation, feature flags  
16-18. **Dependency Mapping** — API → Service → DB chains  
19. **OpenAPI Generation** — Generate Swagger spec  
20. **Report Generation** — Create dashboards + documentation

## External Tools (Optional)

- **PHPStan** — Advanced type checking via Docker (set `run_phpstan: true`)
- **Postman CLI** — OpenAPI validation (auto-detected if installed)
- **Git** — API ownership tracking (set `include_git_metadata: true`)

No local PHP installation required. Tools run via Docker.

## Examples

### Analyze Laravel Project

```bash
cd ~/projects/my-laravel-app
/php-api-discovery --path .
open output/coverage-dashboard.html
```

### Override Framework Detection

```json
{
  "framework": "symfony"
}
```

### Add Missing APIs

```json
{
  "additional_apis": [
    {"method": "GET", "uri": "/internal/health", "domain": "Internal"},
    {"method": "POST", "uri": "/webhooks/github", "domain": "Internal"}
  ]
}
```

### Force Domain Classifications

```json
{
  "domains": {
    "UserController": "Customer",
    "AdminController": "Admin",
    "ApiController": "Generic"
  }
}
```

## Limitations

- Cannot analyze runtime behavior (dynamic routes, reflection-based APIs)
- Incomplete type hints: falls back to PHPDoc or heuristics
- External APIs: only documents internal APIs, not external HTTP calls
- Framework variants: may not recognize custom routing conventions

All uncertain inferences marked with confidence scores in output.

## Documentation

Detailed documentation in `skills/php-api-discovery/references/`:

- `frameworks.md` — Framework-specific route syntax and patterns
- `domain-classification.md` — Business domain taxonomy with keywords
- `confidence-scoring.md` — How confidence scores calculated
- `config-schema.md` — Configuration file JSON schema

## License

MIT

## Repository

GitHub: [bhanuprakashpodugu/php-api-discovery-skills](https://github.com/bhanuprakashpodugu/php-api-discovery-skills)

## Author

bhanuprakashpodugu

---

Built with Claude Code skills framework.
