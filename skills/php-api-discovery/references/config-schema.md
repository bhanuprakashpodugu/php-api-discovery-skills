# Configuration Schema

The skill reads `php-api-discovery.config.json` from your project root for customization.

## JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "PHP API Discovery Configuration",
  "type": "object",
  "properties": {
    "framework": {
      "type": "string",
      "enum": ["laravel", "symfony", "slim", "lumen", "codeigniter", "yii", "zend", "cakephp", "generic"],
      "description": "Override framework auto-detection. If set, skips detection."
    },
    "domains": {
      "type": "object",
      "description": "Override domain classification for specific controllers",
      "additionalProperties": {
        "type": "string",
        "enum": ["Customer", "Content", "T&C", "Auth", "Password", "Email", "Configuration", "Payment", "Search", "Notification", "Admin", "Internal", "Generic"]
      },
      "examples": {
        "CustomerController": "Customer",
        "ArticleController": "Content"
      }
    },
    "additional_apis": {
      "type": "array",
      "description": "Add APIs not automatically discovered (e.g., internal endpoints)",
      "items": {
        "type": "object",
        "required": ["method", "uri"],
        "properties": {
          "method": {
            "type": "string",
            "enum": ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]
          },
          "uri": {
            "type": "string"
          },
          "description": {
            "type": "string"
          },
          "domain": {
            "type": "string"
          }
        }
      }
    },
    "min_confidence": {
      "type": "integer",
      "minimum": 0,
      "maximum": 100,
      "default": 75,
      "description": "Confidence threshold (0-100). Findings below this are flagged as ⚠️ Low Confidence."
    },
    "include_git_metadata": {
      "type": "boolean",
      "default": true,
      "description": "Enable git blame/log analysis to identify API owners and recent changes."
    },
    "run_phpstan": {
      "type": "boolean",
      "default": false,
      "description": "Run PHPStan type analysis via Docker. Improves schema accuracy."
    }
  }
}
```

## Examples

### Minimal Configuration

```json
{
  "framework": "laravel"
}
```

Overrides framework detection to Laravel. Uses all defaults.

### Override Domain Classifications

```json
{
  "framework": "symfony",
  "domains": {
    "UserController": "Customer",
    "BlogController": "Content",
    "AdminController": "Admin"
  }
}
```

Explicitly assign controllers to business domains.

### Add Missing APIs

```json
{
  "additional_apis": [
    {
      "method": "GET",
      "uri": "/health",
      "description": "Health check endpoint",
      "domain": "Internal"
    },
    {
      "method": "POST",
      "uri": "/webhooks/github",
      "description": "GitHub webhook receiver",
      "domain": "Internal"
    }
  ]
}
```

Add APIs not discovered by automatic scanning.

### Full Configuration

```json
{
  "framework": "laravel",
  "domains": {
    "CustomerController": "Customer",
    "ArticleController": "Content",
    "AdminController": "Admin"
  },
  "additional_apis": [
    {
      "method": "GET",
      "uri": "/health",
      "description": "Health check",
      "domain": "Internal"
    }
  ],
  "min_confidence": 80,
  "include_git_metadata": true,
  "run_phpstan": true
}
```

Full customization with all options.

## File Location

Place `php-api-discovery.config.json` in your project root:

```
/path/to/laravel-app/
├── app/
├── config/
├── routes/
├── php-api-discovery.config.json  ← Config file here
└── composer.json
```

## Defaults

If no config file present, the skill uses:

| Setting | Default |
|---------|---------|
| `framework` | Auto-detected from file signatures |
| `domains` | Inferred from controller names |
| `additional_apis` | Empty array |
| `min_confidence` | 75% |
| `include_git_metadata` | true |
| `run_phpstan` | false |

## Tips

- **Slow analysis?** Set `run_phpstan: false` to skip PHPStan (faster but less type information)
- **Missing APIs?** Add them to `additional_apis` with full URI and domain
- **Wrong domain classifications?** Override in `domains` object
- **CI/CD friendliness:** All options CI/CD compatible; no interactive prompts

