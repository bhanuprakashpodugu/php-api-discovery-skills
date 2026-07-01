# Installation Instructions

## Install via NPX

```bash
npx skills add https://github.com/bhanuprakashpodugu/php-api-discovery-skills --skill php-api-discovery
```

This will:
1. Clone the repository
2. Parse `package.json` and `index.js`
3. Install the skill to your Claude Code `~/.claude/skills/` directory
4. Make it available as `/php-api-discovery` command

## Verify Installation

```bash
ls ~/.claude/skills/php-api-discovery/
```

You should see:
- `SKILL.md` — Main skill documentation
- `agents/` — Subagent instructions
- `references/` — Framework patterns, domain taxonomy, confidence scoring
- `scripts/` — Python/Bash utilities
- `evals/` — Test cases

## Usage

```bash
/php-api-discovery --path /path/to/laravel-app
```

Outputs:
- `output/openapi.yaml` — OpenAPI 3.1 spec
- `output/api-inventory.json` — All endpoints
- `output/coverage-dashboard.html` — Interactive report

## Configuration

Create `php-api-discovery.config.json` in your project:

```json
{
  "framework": "laravel",
  "min_confidence": 75,
  "run_phpstan": true
}
```

See `skills/php-api-discovery/references/config-schema.md` for full options.

## Manual Installation (Alternative)

If NPX install fails:

```bash
# Clone the repo
git clone https://github.com/bhanuprakashpodugu/php-api-discovery-skills.git

# Copy to skills directory
cp -r php-api-discovery-skills/skills/php-api-discovery ~/.claude/skills/

# Test
ls ~/.claude/skills/php-api-discovery/SKILL.md
```

## Troubleshooting

**Skill not appearing in Claude Code?**
- Reload Claude Code or restart the editor
- Run `/help` to refresh available skills

**Permission denied on scripts?**
- `chmod +x ~/.claude/skills/php-api-discovery/scripts/*.sh`
- `chmod +x ~/.claude/skills/php-api-discovery/scripts/*.py`

**Docker tools not found?**
- Install Docker: `brew install docker` (macOS)
- Or install Docker Desktop

**PHPStan not running?**
- Ensure Docker is running
- Or set `run_phpstan: false` in config

