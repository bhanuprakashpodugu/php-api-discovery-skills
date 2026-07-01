#!/usr/bin/env python3
"""
Dynamically classify APIs into business domains by analyzing:
- Controller names and methods
- Route URIs and paths
- Database tables/models referenced
- Method implementations and dependencies
- Configuration files and feature flags
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Tuple, Any
from collections import defaultdict

class DomainClassifier:
    """Classify APIs into business domains based on codebase analysis."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.domain_keywords = self._build_domain_keywords()
        self.domains_found = defaultdict(list)
        self.confidence_scores = {}

    def _build_domain_keywords(self) -> Dict[str, Dict[str, List[str]]]:
        """Build comprehensive domain keyword mapping."""
        return {
            "Customer & User": {
                "keywords": ["customer", "user", "profile", "account", "person", "member", "subscriber", "client", "contact"],
                "patterns": [r"customer", r"user.*profile", r"account.*info", r"person"]
            },
            "Authentication": {
                "keywords": ["auth", "login", "logout", "token", "session", "authenticate", "credential"],
                "patterns": [r"auth.*login", r"token.*refresh", r"session.*", r"oauth", r"sanctum"]
            },
            "Authorization & Roles": {
                "keywords": ["permission", "role", "policy", "rbac", "acl", "gate", "authorize"],
                "patterns": [r"permission", r"role.*check", r"can.*user", r"policy"]
            },
            "Password & Security": {
                "keywords": ["password", "forgot", "reset", "recovery", "change.*password", "2fa", "mfa"],
                "patterns": [r"forgot.*password", r"reset.*password", r"change.*password"]
            },
            "Email & Notifications": {
                "keywords": ["email", "verify", "confirmation", "newsletter", "notification", "alert", "subscribe"],
                "patterns": [r"verify.*email", r"email.*verify", r"newsletter", r"notification", r"send.*email"]
            },
            "Content & CMS": {
                "keywords": ["article", "post", "blog", "page", "banner", "cms", "content", "slug", "publish"],
                "patterns": [r"article", r"post", r"blog", r"page.*content", r"banner", r"cms"]
            },
            "Terms & Legal": {
                "keywords": ["terms", "condition", "privacy", "legal", "policy", "consent", "agreement", "compliance"],
                "patterns": [r"terms.*condition", r"privacy.*policy", r"legal", r"consent"]
            },
            "Payment & Order": {
                "keywords": ["payment", "order", "invoice", "transaction", "cart", "checkout", "billing", "price"],
                "patterns": [r"payment", r"order", r"checkout", r"cart", r"billing", r"invoice"]
            },
            "Product & Catalog": {
                "keywords": ["product", "catalog", "inventory", "sku", "price", "stock", "category"],
                "patterns": [r"product", r"catalog", r"inventory", r"sku", r"stock"]
            },
            "Search & Discovery": {
                "keywords": ["search", "filter", "query", "recommend", "discover", "browse"],
                "patterns": [r"search", r"filter", r"query", r"recommend"]
            },
            "Feature Flags": {
                "keywords": ["feature", "flag", "toggle", "enabled", "launch", "rollout", "switch"],
                "patterns": [r"feature.*flag", r"is.*enabled", r"launch.*darkly", r"split\.io"]
            },
            "Configuration": {
                "keywords": ["config", "setting", "environment", "variable", "constant", "setup"],
                "patterns": [r"config.*(?!urate)", r"setting", r"env.*variable", r"constant"]
            },
            "Analytics & Reporting": {
                "keywords": ["analytics", "report", "metric", "statistic", "dashboard", "insight"],
                "patterns": [r"analytics", r"report", r"metric", r"dashboard"]
            },
            "Admin & Management": {
                "keywords": ["admin", "manage", "dashboard", "system", "monitoring", "health"],
                "patterns": [r"admin", r"dashboard", r"system.*manage"]
            },
            "Internal & Infrastructure": {
                "keywords": ["health", "status", "version", "webhook", "internal", "debug"],
                "patterns": [r"health.*check", r"status", r"webhook", r"internal"]
            }
        }

    def classify_routes(self, routes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Classify routes into domains."""
        domain_apis = defaultdict(list)
        confidence_map = {}

        for route in routes:
            uri = route.get("uri", "").lower()
            controller = route.get("controller", "").lower()
            method = route.get("controller_method", "").lower()

            domain, confidence = self._classify_endpoint(uri, controller, method)

            route_key = f"{route.get('method')} {uri}"
            domain_apis[domain].append(route)
            confidence_map[route_key] = {"domain": domain, "confidence": confidence}

        return {
            "domains": dict(domain_apis),
            "confidence": confidence_map,
            "summary": {
                domain: len(apis) for domain, apis in domain_apis.items()
            }
        }

    def _classify_endpoint(self, uri: str, controller: str, method: str) -> Tuple[str, int]:
        """Classify single endpoint and return domain + confidence score."""
        scores = {}

        # Check URI path
        uri_parts = uri.lower().split('/')
        for domain, keywords_dict in self.domain_keywords.items():
            uri_score = 0

            # Check direct keywords
            for part in uri_parts:
                for keyword in keywords_dict["keywords"]:
                    if keyword in part:
                        uri_score += 15

            # Check regex patterns
            for pattern in keywords_dict["patterns"]:
                if re.search(pattern, uri):
                    uri_score += 10

            scores[domain] = uri_score

        # Check controller name
        controller_parts = re.split(r'[_\-]', controller.replace("controller", ""))
        for domain, keywords_dict in self.domain_keywords.items():
            controller_score = 0

            for part in controller_parts:
                for keyword in keywords_dict["keywords"]:
                    if keyword in part:
                        controller_score += 20  # Controller names weighted higher

            scores[domain] += controller_score

        # Check method name
        for domain, keywords_dict in self.domain_keywords.items():
            method_score = 0

            for keyword in keywords_dict["keywords"]:
                if keyword in method:
                    method_score += 15

            scores[domain] += method_score

        # Find best match
        best_domain = max(scores.keys(), key=lambda x: scores[x])
        confidence = min(100, scores[best_domain])

        # If low confidence and no clear match, classify as Generic
        if confidence < 20:
            best_domain = "Generic"
            confidence = 50

        # Normalize confidence to 0-100
        if confidence < 50:
            confidence = 50
        elif confidence > 100:
            confidence = 95

        return best_domain, confidence

    def analyze_database_models(self) -> Dict[str, List[str]]:
        """Scan for database models/tables and infer domains."""
        domain_tables = defaultdict(list)

        # Scan Models directory
        models_dirs = [
            self.project_path / "app" / "Models",
            self.project_path / "src" / "Entity",
            self.project_path / "app" / "Entities",
        ]

        for models_dir in models_dirs:
            if not models_dir.exists():
                continue

            for model_file in models_dir.glob("*.php"):
                model_name = model_file.stem.lower()
                domain, _ = self._classify_endpoint(model_name, model_name, "")

                domain_tables[domain].append(model_file.stem)

        return dict(domain_tables)

    def analyze_feature_flags(self) -> Dict[str, List[str]]:
        """Detect feature flags in config and code."""
        flags = defaultdict(list)

        # Scan config directory
        config_dir = self.project_path / "config"
        if config_dir.exists():
            for config_file in config_dir.glob("*.php"):
                content = config_file.read_text()

                # Look for flag definitions
                pattern = r"['\"]([a-z0-9_-]*feature[a-z0-9_-]*)['\"]|['\"]([a-z0-9_-]*flag[a-z0-9_-]*)['\"]|['\"]([a-z0-9_-]*enabled[a-z0-9_-]*)['\"]"

                for match in re.finditer(pattern, content, re.IGNORECASE):
                    flag_name = (match.group(1) or match.group(2) or match.group(3)).lower()
                    domain, _ = self._classify_endpoint(flag_name, "", "")

                    flags[domain].append(flag_name)

        return dict(flags)

    def analyze_validation_rules(self) -> Dict[str, List[str]]:
        """Extract validation rules and infer domains."""
        rules = defaultdict(list)

        # Scan Laravel Requests directory
        requests_dir = self.project_path / "app" / "Http" / "Requests"
        if requests_dir.exists():
            for request_file in requests_dir.glob("*.php"):
                content = request_file.read_text()

                # Extract class name to infer domain
                class_match = re.search(r"class\s+(\w+)\s+", content)
                if class_match:
                    class_name = class_match.group(1).lower()
                    domain, _ = self._classify_endpoint(class_name, "", "")

                    # Extract validation fields
                    rules_match = re.search(r"return\s*\[\s*([^\]]+)\]", content, re.DOTALL)
                    if rules_match:
                        rules_content = rules_match.group(1)
                        fields = re.findall(r"['\"](\w+)['\"]", rules_content)

                        for field in fields:
                            rules[domain].append(f"{class_name}::{field}")

        return dict(rules)


def classify_domains(project_path: str, routes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Main classification function."""
    classifier = DomainClassifier(project_path)

    result = {
        "routes": classifier.classify_routes(routes),
        "models": classifier.analyze_database_models(),
        "features": classifier.analyze_feature_flags(),
        "validation": classifier.analyze_validation_rules(),
    }

    return result


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: classify_domains.py <project_path> [routes_json]", file=sys.stderr)
        sys.exit(1)

    project_path = sys.argv[1]
    routes = []

    if len(sys.argv) > 2:
        routes = json.loads(sys.argv[2])

    result = classify_domains(project_path, routes)
    print(json.dumps(result, indent=2))
