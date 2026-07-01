#!/usr/bin/env python3
"""
Extract request/response schemas from:
- Laravel FormRequest validation rules
- Symfony Form types and constraints
- PHPDoc annotations
- Type hints on methods
- Database models/migrations
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict

class SchemaExtractor:
    """Extract JSON schemas from PHP code."""

    def __init__(self, project_path: str, framework: str):
        self.project_path = Path(project_path)
        self.framework = framework
        self.validation_rules_map = self._build_validation_rules()

    def _build_validation_rules(self) -> Dict[str, Dict[str, Any]]:
        """Map Laravel/Symfony validation rules to JSON Schema types."""
        return {
            # Laravel rules
            "required": {"required": True},
            "email": {"type": "string", "format": "email"},
            "url": {"type": "string", "format": "uri"},
            "integer": {"type": "integer"},
            "numeric": {"type": "number"},
            "string": {"type": "string"},
            "boolean": {"type": "boolean"},
            "date": {"type": "string", "format": "date"},
            "datetime": {"type": "string", "format": "date-time"},
            "array": {"type": "array"},
            "json": {"type": "object"},
            "regex": {"type": "string"},
            "min": lambda x: {"minLength": int(x) if not x.isdigit() else int(x)},
            "max": lambda x: {"maxLength": int(x) if not x.isdigit() else int(x)},
            "size": lambda x: {"length": int(x)},
            "exists": {"type": "string", "description": "Foreign key reference"},
            "unique": {"description": "Unique constraint"},
        }

    def extract_laravel_schemas(self) -> Dict[str, Dict[str, Any]]:
        """Extract schemas from Laravel FormRequest classes."""
        schemas = {}

        requests_dir = self.project_path / "app" / "Http" / "Requests"
        if not requests_dir.exists():
            return schemas

        for request_file in requests_dir.glob("*.php"):
            content = request_file.read_text()

            # Extract class name
            class_match = re.search(r"class\s+(\w+)\s+", content)
            if not class_match:
                continue

            class_name = class_match.group(1)

            # Extract rules() method
            rules_match = re.search(r"public\s+function\s+rules\s*\(\s*\)\s*(?::\s*array)?\s*\{([^}]+)\}", content, re.DOTALL)
            if not rules_match:
                continue

            rules_content = rules_match.group(1)

            # Parse validation rules
            schema = {
                "type": "object",
                "properties": {},
                "required": []
            }

            # Extract field rules: 'field' => 'required|email|max:255'
            field_pattern = r"['\"](\w+)['\"]\s*=>\s*['\"]([^'\"]+)['\"]"

            for match in re.finditer(field_pattern, rules_content):
                field_name = match.group(1)
                rules = match.group(2).split("|")

                field_schema = {}

                for rule in rules:
                    rule_clean = rule.strip()

                    if rule_clean == "required":
                        schema["required"].append(field_name)
                    elif rule_clean in ["email", "url", "string", "integer", "numeric", "boolean", "array", "json"]:
                        if rule_clean == "numeric":
                            field_schema["type"] = "number"
                        else:
                            field_schema["type"] = rule_clean

                    # Handle rules with parameters
                    elif ":" in rule_clean:
                        rule_name, param = rule_clean.split(":", 1)

                        if rule_name == "min":
                            if field_schema.get("type") == "number":
                                field_schema["minimum"] = int(param)
                            else:
                                field_schema["minLength"] = int(param)

                        elif rule_name == "max":
                            if field_schema.get("type") == "number":
                                field_schema["maximum"] = int(param)
                            else:
                                field_schema["maxLength"] = int(param)

                        elif rule_name == "size":
                            field_schema["length"] = int(param)

                        elif rule_name == "exists":
                            field_schema["description"] = f"Foreign key: {param}"

                        elif rule_name == "in":
                            values = param.split(",")
                            field_schema["enum"] = [v.strip() for v in values]

                # Default to string if no type specified
                if "type" not in field_schema and field_schema:
                    field_schema["type"] = "string"

                if field_schema:
                    schema["properties"][field_name] = field_schema

            if schema["properties"]:
                schemas[class_name] = schema

        return schemas

    def extract_symfony_schemas(self) -> Dict[str, Dict[str, Any]]:
        """Extract schemas from Symfony Form types and constraints."""
        schemas = {}

        # Scan Forms directory
        forms_dirs = [
            self.project_path / "src" / "Form",
            self.project_path / "app" / "Form",
        ]

        for forms_dir in forms_dirs:
            if not forms_dir.exists():
                continue

            for form_file in forms_dir.glob("*.php"):
                content = form_file.read_text()

                # Extract class name
                class_match = re.search(r"class\s+(\w+)\s+", content)
                if not class_match:
                    continue

                class_name = class_match.group(1)

                schema = {
                    "type": "object",
                    "properties": {},
                    "required": []
                }

                # Extract add() calls: $builder->add('field', StringType::class)
                field_pattern = r"\->add\s*\(\s*['\"](\w+)['\"],\s*(\w+)"

                for match in re.finditer(field_pattern, content):
                    field_name = match.group(1)
                    field_type = match.group(2)

                    field_schema = self._symfony_type_to_schema(field_type)
                    schema["properties"][field_name] = field_schema

                    # Check for constraints (required)
                    constraints_pattern = rf"\->add\s*\(\s*['\"]?{field_name}['\"]?[^)]*'required'\s*=>\s*true"
                    if re.search(constraints_pattern, content):
                        schema["required"].append(field_name)

                if schema["properties"]:
                    schemas[class_name] = schema

        return schemas

    def _symfony_type_to_schema(self, type_name: str) -> Dict[str, Any]:
        """Convert Symfony form type to JSON Schema."""
        type_map = {
            "StringType": {"type": "string"},
            "IntegerType": {"type": "integer"},
            "NumberType": {"type": "number"},
            "BooleanType": {"type": "boolean"},
            "DateType": {"type": "string", "format": "date"},
            "DateTimeType": {"type": "string", "format": "date-time"},
            "EmailType": {"type": "string", "format": "email"},
            "UrlType": {"type": "string", "format": "uri"},
            "ChoiceType": {"type": "string", "enum": []},
            "CollectionType": {"type": "array"},
        }

        return type_map.get(type_name, {"type": "string"})

    def extract_model_schemas(self) -> Dict[str, Dict[str, Any]]:
        """Extract schemas from Eloquent/Doctrine models."""
        schemas = {}

        # Scan Models directory
        models_dirs = [
            self.project_path / "app" / "Models",
            self.project_path / "src" / "Entity",
        ]

        for models_dir in models_dirs:
            if not models_dir.exists():
                continue

            for model_file in models_dir.glob("*.php"):
                content = model_file.read_text()

                # Extract class name
                class_match = re.search(r"class\s+(\w+)\s+", content)
                if not class_match:
                    continue

                class_name = class_match.group(1)

                schema = {
                    "type": "object",
                    "properties": {},
                }

                # Extract protected/public properties with type hints
                property_pattern = r"(protected|public|private)\s+(\??\w+)\s+\$(\w+)"

                for match in re.finditer(property_pattern, content):
                    prop_type = match.group(2)
                    prop_name = match.group(3)

                    prop_schema = self._php_type_to_schema(prop_type)
                    schema["properties"][prop_name] = prop_schema

                if schema["properties"]:
                    schemas[class_name] = schema

        return schemas

    def _php_type_to_schema(self, php_type: str) -> Dict[str, Any]:
        """Convert PHP type hint to JSON Schema."""
        type_map = {
            "string": {"type": "string"},
            "int": {"type": "integer"},
            "float": {"type": "number"},
            "bool": {"type": "boolean"},
            "array": {"type": "array"},
            "DateTime": {"type": "string", "format": "date-time"},
            "date": {"type": "string", "format": "date"},
            "?string": {"type": ["string", "null"]},
            "?int": {"type": ["integer", "null"]},
        }

        # Handle nullable types
        if php_type.startswith("?"):
            base_type = php_type[1:]
            base_schema = type_map.get(base_type, {"type": "string"})
            base_schema["type"] = [base_schema.get("type", "string"), "null"]
            return base_schema

        return type_map.get(php_type, {"type": "string"})

    def extract_all_schemas(self) -> Dict[str, Any]:
        """Extract all schemas."""
        return {
            "laravel_forms": self.extract_laravel_schemas(),
            "symfony_forms": self.extract_symfony_schemas(),
            "models": self.extract_model_schemas(),
        }


def extract_schemas(project_path: str, framework: str) -> Dict[str, Any]:
    """Main schema extraction function."""
    extractor = SchemaExtractor(project_path, framework)
    return extractor.extract_all_schemas()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: extract_schemas.py <project_path> [framework]", file=sys.stderr)
        sys.exit(1)

    project_path = sys.argv[1]
    framework = sys.argv[2] if len(sys.argv) > 2 else "laravel"

    schemas = extract_schemas(project_path, framework)
    print(json.dumps(schemas, indent=2))
