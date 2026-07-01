#!/usr/bin/env python3
"""
Extract API routes from PHP framework files.
Supports Laravel, Symfony, Slim, CodeIgniter, Yii, CakePHP, Zend, Lumen.
"""

import re
import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional

class RouteExtractor:
    """Extract routes from framework-specific files."""

    def __init__(self, project_path: str, framework: str):
        self.project_path = Path(project_path)
        self.framework = framework
        self.routes = []

    def extract(self) -> List[Dict[str, Any]]:
        """Main extraction method."""
        if self.framework == "laravel" or self.framework == "lumen":
            self._extract_laravel()
        elif self.framework == "symfony":
            self._extract_symfony()
        elif self.framework == "slim":
            self._extract_slim()
        elif self.framework == "codeigniter":
            self._extract_codeigniter()
        elif self.framework == "cakephp":
            self._extract_cakephp()
        elif self.framework == "yii":
            self._extract_yii()
        elif self.framework == "zend":
            self._extract_zend()
        else:
            self._extract_generic()

        return self.routes

    def _extract_laravel(self):
        """Extract routes from Laravel routes/api.php and routes/web.php."""
        route_files = [
            self.project_path / "routes" / "api.php",
            self.project_path / "routes" / "web.php",
        ]

        for route_file in route_files:
            if not route_file.exists():
                continue

            content = route_file.read_text()

            # Parse Route::get/post/put/delete/patch patterns
            patterns = [
                (r"Route::(\w+)\(['\"]([^'\"]+)['\"](?:,\s*\[([^\]]+)\])?\)", "method_controller"),
                (r"Route::(apiResource|resource)\(['\"]([^'\"]+)['\"],\s*([^\)]+)\)", "resource"),
                (r"\$router->(\w+)\(['\"]([^'\"]+)['\"],\s*([^)]+)\)", "lumen"),
            ]

            for pattern, match_type in patterns:
                for match in re.finditer(pattern, content):
                    if match_type == "method_controller":
                        method = match.group(1).upper()
                        uri = match.group(2)
                        handler = match.group(3) if match.group(3) else "unknown"

                        self._parse_handler(method, uri, handler, route_file)

                    elif match_type == "resource":
                        resource_name = match.group(2)
                        handler = match.group(3)

                        # Generate CRUD routes for resource
                        self._generate_resource_routes(resource_name, handler)

                    elif match_type == "lumen":
                        method = match.group(1).upper()
                        uri = match.group(2)
                        handler = match.group(3)

                        self._parse_handler(method, uri, handler, route_file)

    def _extract_symfony(self):
        """Extract routes from Symfony config/routes/ or controller attributes."""
        routes_dir = self.project_path / "config" / "routes"

        if routes_dir.exists():
            for route_file in routes_dir.glob("*.yaml"):
                content = route_file.read_text()

                # Parse YAML route definitions
                # Example:
                # users:
                #   path: /users
                #   controller: App\Controller\UserController::index
                #   methods: [GET]

                lines = content.split('\n')
                i = 0
                while i < len(lines):
                    line = lines[i]

                    if ':' in line and not line.strip().startswith('#'):
                        route_name = line.split(':')[0].strip()
                        path = None
                        controller = None
                        method = "GET"

                        # Look ahead for path, controller, methods
                        j = i + 1
                        while j < len(lines) and lines[j].startswith('  '):
                            if 'path:' in lines[j]:
                                path = lines[j].split('path:')[1].strip().strip("'\"")
                            if 'controller:' in lines[j]:
                                controller = lines[j].split('controller:')[1].strip().strip("'\"")
                            if 'methods:' in lines[j]:
                                methods_str = lines[j].split('methods:')[1].strip()
                                methods = re.findall(r'\[([^\]]+)\]', methods_str)
                                if methods:
                                    method = methods[0].split(',')[0].strip().strip("'\"")
                            j += 1

                        if path and controller:
                            self.routes.append({
                                "method": method,
                                "uri": path,
                                "controller": controller,
                                "controller_method": controller.split("::")[-1] if "::" in controller else "index",
                                "framework": self.framework,
                                "confidence": 90
                            })

                    i += 1

    def _extract_slim(self):
        """Extract routes from Slim index.php or bootstrap files."""
        bootstrap_files = [
            self.project_path / "index.php",
            self.project_path / "src" / "bootstrap.php",
            self.project_path / "public" / "index.php",
        ]

        for bootstrap_file in bootstrap_files:
            if not bootstrap_file.exists():
                continue

            content = bootstrap_file.read_text()

            # Parse $app->get/post/put/delete patterns
            pattern = r"\$(?:app|router)->(\w+)\(['\"]([^'\"]+)['\"],\s*([^)]+)\)"

            for match in re.finditer(pattern, content):
                method = match.group(1).upper()
                uri = match.group(2)
                handler = match.group(3)

                self._parse_handler(method, uri, handler, bootstrap_file)

    def _extract_codeigniter(self):
        """Extract routes from CodeIgniter app/Config/Routes.php."""
        routes_file = self.project_path / "app" / "Config" / "Routes.php"

        if not routes_file.exists():
            return

        content = routes_file.read_text()

        # Parse $routes->get/post/put/delete patterns
        pattern = r"\$routes->(\w+)\(['\"]([^'\"]+)['\"],\s*([^)]+)\)"

        for match in re.finditer(pattern, content):
            method = match.group(1).upper()
            uri = match.group(2)
            handler = match.group(3)

            self._parse_handler(method, uri, handler, routes_file)

    def _extract_cakephp(self):
        """Extract routes from CakePHP config/routes.php."""
        routes_file = self.project_path / "config" / "routes.php"

        if not routes_file.exists():
            return

        content = routes_file.read_text()

        # Parse Router->connect patterns
        pattern = r"Router::connect\(['\"]([^'\"]+)['\"],\s*\[([^\]]+)\]"

        for match in re.finditer(pattern, content):
            uri = match.group(1)
            config = match.group(2)

            method = "GET"
            controller = "index"

            if "controller" in config:
                controller = re.search(r"['\"]controller['\"]\s*=>\s*['\"]([^'\"]+)['\"]", config)
                if controller:
                    controller = controller.group(1)

            self.routes.append({
                "method": method,
                "uri": uri,
                "controller": controller,
                "framework": self.framework,
                "confidence": 80
            })

    def _extract_yii(self):
        """Extract routes from Yii config/web.php."""
        config_file = self.project_path / "config" / "web.php"

        if not config_file.exists():
            return

        content = config_file.read_text()

        # Parse urlManager routes
        pattern = r"['\"]([^'\"]+)['\"]\s*=>\s*['\"]([^'\"]+)['\"]"

        for match in re.finditer(pattern, content):
            uri = match.group(1)
            handler = match.group(2)

            method = "GET"
            if "create" in uri or "store" in uri:
                method = "POST"
            elif "update" in uri:
                method = "PUT"
            elif "delete" in uri or "destroy" in uri:
                method = "DELETE"

            self.routes.append({
                "method": method,
                "uri": uri,
                "controller": handler,
                "framework": self.framework,
                "confidence": 75
            })

    def _extract_zend(self):
        """Extract routes from Zend/Laminas config/module.config.php."""
        config_files = list(self.project_path.glob("config/module*.php"))

        for config_file in config_files:
            content = config_file.read_text()

            # Look for 'routes' => [ patterns
            if "'routes'" in content or '"routes"' in content:
                # Parse route definitions (simplified)
                pattern = r"['\"]([a-z0-9_-]+)['\"]\s*=>\s*\[([^\]]+)\]"

                for match in re.finditer(pattern, content):
                    route_name = match.group(1)
                    route_config = match.group(2)

                    # Extract method and path
                    path_match = re.search(r"['\"]route['\"]\s*=>\s*['\"]([^'\"]+)['\"]", route_config)
                    method_match = re.search(r"['\"]methods['\"]\s*=>\s*\[([^\]]+)\]", route_config)

                    if path_match:
                        uri = path_match.group(1)
                        method = "GET"

                        if method_match:
                            methods = method_match.group(1)
                            for m in ["POST", "PUT", "DELETE", "PATCH"]:
                                if m in methods.upper():
                                    method = m
                                    break

                        self.routes.append({
                            "method": method,
                            "uri": uri,
                            "controller": route_name,
                            "framework": self.framework,
                            "confidence": 75
                        })

    def _extract_generic(self):
        """Fallback: scan for common HTTP method patterns."""
        for php_file in self.project_path.rglob("*.php"):
            content = php_file.read_text()

            # Look for function/method definitions with HTTP hints
            if "Route::" in content or "get(" in content or "post(" in content or "put(" in content:
                # Extract basic patterns
                pattern = r"(get|post|put|delete|patch)\(['\"]([^'\"]+)['\"]"

                for match in re.finditer(pattern, content, re.IGNORECASE):
                    method = match.group(1).upper()
                    uri = match.group(2)

                    self.routes.append({
                        "method": method,
                        "uri": uri,
                        "controller": php_file.stem,
                        "framework": "generic",
                        "confidence": 60
                    })

    def _parse_handler(self, method: str, uri: str, handler: str, source_file: Path):
        """Parse handler string and extract controller/method."""
        controller = "unknown"
        controller_method = "index"

        # Laravel: [ControllerClass::class, 'method']
        match = re.search(r"::class,\s*['\"](\w+)['\"]", handler)
        if match:
            controller_method = match.group(1)
            controller_match = re.search(r"(\w+)::class", handler)
            if controller_match:
                controller = controller_match.group(1)

        # Laravel controller@method syntax
        if "@" in handler:
            parts = handler.split("@")
            controller = parts[0].strip("'\" ")
            controller_method = parts[1].strip("'\" ")

        # Slim: Class::method
        if "::" in handler and "class" not in handler:
            parts = handler.split("::")
            controller = parts[0].strip("'\" ")
            controller_method = parts[1].strip("'\" ")

        self.routes.append({
            "method": method,
            "uri": uri,
            "controller": controller,
            "controller_method": controller_method,
            "source_file": str(source_file),
            "framework": self.framework,
            "confidence": 85
        })

    def _generate_resource_routes(self, resource: str, handler: str):
        """Generate CRUD routes for resource."""
        resource_singular = resource.rstrip('s')

        crud_routes = [
            ("GET", f"/{resource}", "index"),
            ("POST", f"/{resource}", "store"),
            ("GET", f"/{resource}/{{{resource_singular}_id}}", "show"),
            ("PUT", f"/{resource}/{{{resource_singular}_id}}", "update"),
            ("DELETE", f"/{resource}/{{{resource_singular}_id}}", "destroy"),
        ]

        for method, uri, controller_method in crud_routes:
            self.routes.append({
                "method": method,
                "uri": uri,
                "controller": handler.strip("'\" "),
                "controller_method": controller_method,
                "framework": self.framework,
                "confidence": 90
            })


def extract_routes(project_path: str, framework: str) -> List[Dict[str, Any]]:
    """Extract routes from project."""
    extractor = RouteExtractor(project_path, framework)
    return extractor.extract()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: extract_routes.py <project_path> <framework>", file=sys.stderr)
        sys.exit(1)

    project_path = sys.argv[1]
    framework = sys.argv[2]

    routes = extract_routes(project_path, framework)
    print(json.dumps(routes, indent=2))
