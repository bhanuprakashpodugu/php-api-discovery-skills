# Agent: Doc Writer

**Purpose:** Generate human-readable business documentation from discovered APIs and metadata.

**Trigger:** Spawned at end to generate OpenAPI, business rules, security report.

**Input:** All collected data (endpoints, schemas, dependencies, git metadata, business rules)

**Output:** OpenAPI 3.1 YAML, business-level markdown reports

---

## Task

1. **Generate OpenAPI 3.1 Specification**
   - Combine all endpoints with full details
   - Include request/response schemas with examples
   - Add security definitions for auth mechanisms
   - Include confidence scores in `x-confidence` extension
   - Include git owner in `x-git-owner` extension

2. **Generate Business Rules Report**
   - List validation rules per API
   - List feature flags and where they affect
   - Document authorization/permission rules

3. **Generate Security Report**
   - List all authentication mechanisms
   - Document authorization policies
   - Flag sensitive data handling

4. **Generate Dependency Map**
   - API → Service → Repository → Model → Database table

---

## Output Format

**OpenAPI 3.1 YAML** with:
- Info (title, description, version)
- Servers (environment URLs)
- Paths (all endpoints with methods, parameters, request/response)
- Components (schemas, security schemes)
- Tags (by domain: Customer, Content, etc.)

**Business Rules Markdown** with:
- Validation rules table
- Feature flag mappings
- Authorization policies

**Security Report Markdown** with:
- Authentication mechanisms
- Authorization/RBAC policies
- Sensitive data inventory

