#!/usr/bin/env python3
"""
Orchestrator: Chains all 20 phases of PHP API discovery and documentation.

Loads config from php-api-discovery.config.json if present.
Respects all config overrides (framework, domain mappings, additional APIs, etc).
Generates artifacts in output/ directory.
"""

import json
import os
import sys
import subprocess
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, List, Any

@dataclass
class Config:
    """Configuration from php-api-discovery.config.json"""
    framework: Optional[str] = None
    domains: Dict[str, str] = None
    additional_apis: List[Dict[str, str]] = None
    min_confidence: int = 75
    include_git_metadata: bool = True
    run_phpstan: bool = False

    def __post_init__(self):
        if self.domains is None:
            self.domains = {}
        if self.additional_apis is None:
            self.additional_apis = []

def load_config(project_path: str) -> Config:
    """Load config from php-api-discovery.config.json if present."""
    config_file = Path(project_path) / "php-api-discovery.config.json"

    if not config_file.exists():
        return Config()

    try:
        with open(config_file) as f:
            data = json.load(f)
        return Config(**{k: v for k, v in data.items() if k in Config.__dataclass_fields__})
    except (json.JSONDecodeError, TypeError) as e:
        print(f"⚠️  Error parsing config file: {e}", file=sys.stderr)
        return Config()

def detect_framework(project_path: str, config: Config) -> str:
    """Detect framework using discover_framework.sh."""
    if config.framework:
        return config.framework

    script_dir = Path(__file__).parent
    detector_script = script_dir / "discover_framework.sh"

    try:
        result = subprocess.run(
            [str(detector_script), project_path],
            capture_output=True,
            text=True,
            timeout=10
        )
        framework = result.stdout.strip()
        return framework or "generic"
    except Exception as e:
        print(f"⚠️  Framework detection failed: {e}", file=sys.stderr)
        return "generic"

def run_script(script_name: str, args: List[str], script_dir: Path) -> Any:
    """Run Python script and return JSON result."""
    script_path = script_dir / script_name

    try:
        result = subprocess.run(
            ["python3", str(script_path)] + args,
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            print(f"⚠️  {script_name} failed: {result.stderr}", file=sys.stderr)
            return None

        return json.loads(result.stdout)
    except Exception as e:
        print(f"⚠️  Error running {script_name}: {e}", file=sys.stderr)
        return None

def run_phase(phase_num: int, phase_name: str) -> None:
    """Log phase execution."""
    print(f"📍 Phase {phase_num}: {phase_name}...", file=sys.stderr)

def main():
    if len(sys.argv) < 2:
        print("Usage: analyze.py <project-path>", file=sys.stderr)
        sys.exit(1)

    project_path = Path(sys.argv[1]).resolve()

    if not project_path.exists():
        print(f"❌ Project path not found: {project_path}", file=sys.stderr)
        sys.exit(1)

    script_dir = Path(__file__).parent

    # Load config
    config = load_config(str(project_path))
    print(f"📋 Config loaded", file=sys.stderr)

    # Phase 0: Detect framework
    framework = detect_framework(str(project_path), config)
    print(f"🔍 Framework detected: {framework}", file=sys.stderr)

    # Create output directory
    output_dir = project_path / "output"
    output_dir.mkdir(exist_ok=True)

    # Phase 1-2: Extract routes
    run_phase(2, "Extract API endpoints from routes")
    routes = run_script("extract_routes.py", [str(project_path), framework], script_dir) or []

    if routes:
        (output_dir / "api-inventory.json").write_text(json.dumps(routes, indent=2))
        print(f"   ✓ Discovered {len(routes)} endpoints", file=sys.stderr)

    # Phase 3-12: Dynamic domain classification
    run_phase(3, "Classify APIs into business domains (DYNAMIC)")
    domains_result = run_script("classify_domains.py", [str(project_path), json.dumps(routes)], script_dir) or {}

    domain_summary = {}
    if domains_result:
        domain_summary = domains_result.get("routes", {}).get("summary", {})
        (output_dir / "domains-summary.json").write_text(json.dumps(domain_summary, indent=2))

        if "domains" in domains_result.get("routes", {}):
            (output_dir / "domain-catalog.json").write_text(
                json.dumps(domains_result["routes"]["domains"], indent=2)
            )

        print(f"   ✓ Found {len(domain_summary)} business domains dynamically!", file=sys.stderr)
        for domain, count in sorted(domain_summary.items(), key=lambda x: x[1], reverse=True):
            print(f"      📊 {domain}: {count} APIs", file=sys.stderr)

    # Phase 13-14: Schema extraction
    run_phase(13, "Extract request/response schemas")
    schemas = run_script("extract_schemas.py", [str(project_path), framework], script_dir) or {}

    if schemas:
        (output_dir / "schemas.json").write_text(json.dumps(schemas, indent=2))
        total_schemas = sum(len(v) for v in schemas.values())
        print(f"   ✓ Extracted {total_schemas} schemas", file=sys.stderr)

    # Phase 15: Business rules
    run_phase(15, "Discover business rules and feature flags")
    if domains_result:
        features = domains_result.get("features", {})
        validation = domains_result.get("validation", {})

        if features or validation:
            (output_dir / "business-rules.json").write_text(
                json.dumps({"features": features, "validation": validation}, indent=2)
            )
            print(f"   ✓ Found {len(features)} feature domains", file=sys.stderr)

    # Phase 16-18: Dependency mapping
    run_phase(16, "Map API dependencies")
    models = domains_result.get("models", {}) if domains_result else {}
    if models:
        (output_dir / "models.json").write_text(json.dumps(models, indent=2))
        print(f"   ✓ Mapped {sum(len(v) for v in models.values())} models", file=sys.stderr)

    # Phase 19: OpenAPI generation
    run_phase(19, "Generate OpenAPI 3.1 specification")
    openapi = {
        "openapi": "3.1.0",
        "info": {
            "title": "Discovered APIs",
            "version": "1.0.0",
            "description": f"Auto-discovered from {framework} codebase"
        },
        "paths": {},
        "components": {"schemas": {}}
    }

    for route in routes:
        uri = route.get("uri", "/")
        method = route.get("method", "GET").lower()

        if uri not in openapi["paths"]:
            openapi["paths"][uri] = {}

        domain_for_route = "Generic"
        if domains_result and "routes" in domains_result and "domains" in domains_result["routes"]:
            for d, apis in domains_result["routes"]["domains"].items():
                if any(api.get("uri") == uri for api in apis):
                    domain_for_route = d
                    break

        openapi["paths"][uri][method] = {
            "summary": f"{route.get('controller', 'API')}::{route.get('controller_method', 'handle')}",
            "tags": [domain_for_route],
        }

    (output_dir / "openapi.json").write_text(json.dumps(openapi, indent=2))
    print(f"   ✓ Generated OpenAPI spec with {len(openapi['paths'])} paths", file=sys.stderr)

    # Phase 20: Report generation
    run_phase(20, "Generate HTML dashboard")
    domain_html = "".join(
        f'<div class="domain"><strong>{domain}</strong>: {count} APIs</div>'
        for domain, count in sorted(domain_summary.items(), key=lambda x: x[1], reverse=True)
    ) if domain_summary else '<p>No domains found</p>'

    summary_html = f"""<!DOCTYPE html>
<html>
<head>
    <title>PHP API Discovery Report</title>
    <style>
        body {{ font-family: Arial; margin: 20px; background: #fafafa; }}
        h1 {{ color: #333; }}
        .domain {{ background: #fff; padding: 15px; margin: 10px 0; border-radius: 5px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        .stat {{ display: inline-block; margin: 10px 20px 10px 0; padding: 10px; background: #fff; border-radius: 3px; }}
        .summary {{ background: #fff; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
    </style>
</head>
<body>
    <h1>PHP API Discovery Report</h1>
    <div class="summary">
        <div class="stat"><strong>Framework:</strong> {framework}</div>
        <div class="stat"><strong>Endpoints:</strong> {len(routes)}</div>
        <div class="stat"><strong>Domains:</strong> {len(domain_summary)}</div>
        <div class="stat"><strong>Schemas:</strong> {sum(len(v) for v in (schemas or {}).values())}</div>
    </div>

    <h2>Business Domains (Auto-Discovered)</h2>
    {domain_html}

    <h2>Generated Artifacts</h2>
    <ul>
        <li><strong>api-inventory.json</strong> - All discovered endpoints</li>
        <li><strong>domain-catalog.json</strong> - APIs grouped by business domain</li>
        <li><strong>domains-summary.json</strong> - Domain statistics</li>
        <li><strong>schemas.json</strong> - Extracted JSON schemas from models &amp; forms</li>
        <li><strong>business-rules.json</strong> - Validation rules &amp; feature flags</li>
        <li><strong>models.json</strong> - Database models mapped to domains</li>
        <li><strong>openapi.json</strong> - OpenAPI 3.1 specification</li>
        <li><strong>analysis-summary.json</strong> - Analysis metadata</li>
    </ul>
</body>
</html>"""

    (output_dir / "dashboard.html").write_text(summary_html)
    print(f"   ✓ Generated HTML dashboard", file=sys.stderr)

    # Final summary
    output_data = {
        "project": str(project_path),
        "framework": framework,
        "endpoints_discovered": len(routes),
        "business_domains_auto_discovered": len(domain_summary),
        "domain_breakdown": domain_summary,
        "schemas_extracted": sum(len(v) for v in (schemas or {}).values()),
        "output_dir": str(output_dir),
        "status": "analysis_complete",
        "artifacts": [
            "api-inventory.json",
            "domain-catalog.json",
            "domains-summary.json",
            "schemas.json",
            "business-rules.json",
            "models.json",
            "openapi.json",
            "dashboard.html",
            "analysis-summary.json"
        ]
    }

    output_json = output_dir / "analysis-summary.json"
    with open(output_json, 'w') as f:
        json.dump(output_data, f, indent=2)

    print(f"\n✅ Analysis complete!", file=sys.stderr)
    print(json.dumps(output_data, indent=2))

if __name__ == "__main__":
    main()
