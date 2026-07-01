#!/bin/bash
# Detect PHP framework by scanning for framework-specific file signatures
# Respects config override: if framework specified in config.json, returns that

set -euo pipefail

PROJECT_PATH="${1:-.}"
CONFIG_FILE="$PROJECT_PATH/php-api-discovery.config.json"

# Check config override first
if [ -f "$CONFIG_FILE" ]; then
  FRAMEWORK=$(grep -o '"framework"[^:]*:[^"]*"[^"]*"' "$CONFIG_FILE" 2>/dev/null | cut -d'"' -f4 || true)
  if [ -n "$FRAMEWORK" ]; then
    echo "$FRAMEWORK"
    exit 0
  fi
fi

# Framework detection by file signatures
detect_framework() {
  local path="$1"

  # Laravel (composer.json contains laravel/framework)
  if [ -f "$path/composer.json" ] && grep -q "laravel/framework" "$path/composer.json" 2>/dev/null; then
    echo "laravel"
    return 0
  fi

  # Lumen (composer.json contains laravel/lumen-framework)
  if [ -f "$path/composer.json" ] && grep -q "laravel/lumen-framework" "$path/composer.json" 2>/dev/null; then
    echo "lumen"
    return 0
  fi

  # Symfony (symfony.lock or symfony/console in composer.json)
  if [ -f "$path/symfony.lock" ] || ([ -f "$path/composer.json" ] && grep -q "symfony/console" "$path/composer.json" 2>/dev/null); then
    echo "symfony"
    return 0
  fi

  # CakePHP (config/app.php and config/routes.php exist)
  if [ -f "$path/config/app.php" ] && [ -f "$path/config/routes.php" ]; then
    if grep -q "CakePHP" "$path/config/app.php" 2>/dev/null; then
      echo "cakephp"
      return 0
    fi
  fi

  # CodeIgniter (app/Config/Routes.php)
  if [ -f "$path/app/Config/Routes.php" ] && [ -f "$path/app/Config/App.php" ]; then
    echo "codeigniter"
    return 0
  fi

  # Yii (yii/yii2-framework in composer.json or yii console)
  if [ -f "$path/composer.json" ] && grep -q "yiisoft/yii2" "$path/composer.json" 2>/dev/null; then
    echo "yii"
    return 0
  fi

  # Zend/Laminas (composer.json with zendframework or laminas)
  if [ -f "$path/composer.json" ]; then
    if grep -q "zendframework" "$path/composer.json" 2>/dev/null || grep -q "laminas" "$path/composer.json" 2>/dev/null; then
      echo "zend"
      return 0
    fi
  fi

  # Slim (slim/slim in composer.json)
  if [ -f "$path/composer.json" ] && grep -q "slim/slim" "$path/composer.json" 2>/dev/null; then
    echo "slim"
    return 0
  fi

  # Generic PHP (no specific framework detected)
  echo "generic"
  return 0
}

detect_framework "$PROJECT_PATH"
