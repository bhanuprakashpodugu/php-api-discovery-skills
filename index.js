#!/usr/bin/env node

/**
 * PHP API Discovery Skills Installer
 *
 * Exports skill manifests for Claude Code `npx skills add` command.
 * Usage: npx skills add https://github.com/czlonkowski/php-api-discovery-skills --skill php-api-discovery
 */

module.exports = {
  skills: [
    {
      name: 'php-api-discovery',
      path: './skills/php-api-discovery'
    }
  ]
};
