# Business Domain Classification Taxonomy

This taxonomy classifies REST APIs into business domains. Use keywords and controller/method names to assign APIs to domains.

---

## Customer & User Domain

**Keywords:** `customer`, `user`, `profile`, `account`, `person`, `member`, `subscriber`

**API Examples:**

- `POST /customer/register` — Customer registration
- `POST /customer/login` — Customer authentication
- `GET /customer/profile` — Customer profile retrieval
- `PUT /customer/profile` — Customer profile update
- `GET /customer/preferences` — User preferences
- `GET /customers/{id}` — Customer details

**Confidence Indicators:**

- ✅ High: Controller named `CustomerController`, `UserController`
- ✅ High: Methods: `register()`, `login()`, `profile()`, `getCustomer()`
- ⚠️ Medium: Generic methods (`get()`, `list()`) with customer context
- ❌ Low: Ambiguous names without clear customer context

---

## Authentication & Authorization

**Keywords:** `auth`, `login`, `logout`, `token`, `session`, `permission`, `role`, `oauth`, `password`

**API Examples:**

- `POST /auth/login` — User login
- `POST /auth/logout` — User logout
- `POST /auth/refresh-token` — Refresh JWT token
- `GET /auth/validate-token` — Validate token
- `GET /permissions/{role}` — Role permissions
- `POST /oauth/authorize` — OAuth authorization

**Confidence Indicators:**

- ✅ High: Controller named `AuthController`, `AuthenticationController`, `OAuthController`
- ✅ High: Methods: `login()`, `logout()`, `refresh()`, `validate()`
- ✅ High: Middleware indicating auth: `auth:sanctum`, `@auth`, `authenticated`
- ⚠️ Medium: Routes with `/auth/` prefix but unclear purpose

---

## Password Management

**Keywords:** `password`, `forgot`, `reset`, `change`, `recovery`

**API Examples:**

- `POST /password/forgot` — Forgot password request
- `POST /password/reset` — Reset password
- `PUT /password/change` — Change password (authenticated)
- `POST /password/verify-token` — Verify reset token

**Confidence Indicators:**

- ✅ High: Methods: `forgotPassword()`, `resetPassword()`, `changePassword()`
- ✅ High: Route paths containing `password`
- ⚠️ Medium: Generic parameter names without context

---

## Email Management

**Keywords:** `email`, `verify`, `confirmation`, `newsletter`, `notification`, `subscribe`

**API Examples:**

- `POST /email/verify` — Verify email address
- `POST /email/resend-verification` — Resend verification
- `PUT /email/change` — Change email
- `POST /newsletter/subscribe` — Newsletter subscription
- `GET /notifications/email-preferences` — Email preferences

**Confidence Indicators:**

- ✅ High: Methods: `verifyEmail()`, `sendVerification()`, `subscribeNewsletter()`
- ✅ High: Request body with `email` field and validation
- ⚠️ Medium: Generic notification endpoints

---

## Content & CMS

**Keywords:** `content`, `article`, `post`, `blog`, `page`, `banner`, `cms`, `slug`, `publish`

**API Examples:**

- `GET /articles` — List articles
- `GET /articles/{slug}` — Article details
- `POST /articles` — Create article (admin)
- `PUT /articles/{id}` — Update article
- `DELETE /articles/{id}` — Delete article
- `GET /banners` — Get banners/promotions
- `GET /pages/faqs` — FAQs page

**Confidence Indicators:**

- ✅ High: Controller named `ArticleController`, `ContentController`, `CmsController`
- ✅ High: Methods: `list()`, `show()`, `publish()`, `archive()`
- ✅ High: Presence of `slug`, `published_at`, `content` fields
- ⚠️ Medium: Generic endpoints with page/content context

---

## Terms, Conditions & Legal

**Keywords:** `terms`, `conditions`, `privacy`, `legal`, `policy`, `consent`, `agreement`, `compliance`

**API Examples:**

- `GET /terms` — Terms of service
- `GET /privacy` — Privacy policy
- `POST /consent/accept` — Accept terms/privacy
- `GET /legal/version` — Legal documents with versioning
- `GET /compliance/policies` — Compliance policies

**Confidence Indicators:**

- ✅ High: Route paths containing `terms`, `privacy`, `legal`
- ✅ High: Methods: `acceptTerms()`, `getPrivacyPolicy()`, `consentTracking()`
- ✅ High: Response includes `version`, `effective_date`, `accepted_at`

---

## Feature Flags & Configuration

**Keywords:** `flag`, `feature`, `config`, `setting`, `environment`, `toggle`, `switch`, `capability`

**API Examples:**

- `GET /features/flags` — All feature flags
- `GET /features/flags/{key}` — Specific feature flag
- `POST /configuration/update` — Update configuration
- `GET /config/countries` — Supported countries
- `GET /config/currencies` — Supported currencies

**Confidence Indicators:**

- ✅ High: Methods: `getFeatureFlags()`, `isFeatureEnabled()`, `getConfiguration()`
- ✅ High: Code patterns: `featureEnabled()`, `LaunchDarkly SDK`, `config('feature')`
- ✅ High: Response includes `enabled`, `rollout_percentage`, `active`
- ⚠️ Medium: Generic configuration without feature context

---

## Payment & Financial

**Keywords:** `payment`, `invoice`, `transaction`, `order`, `cart`, `checkout`, `bill`, `price`, `coupon`

**API Examples:**

- `POST /orders` — Create order
- `GET /orders/{id}` — Order details
- `POST /checkout/process` — Process checkout
- `GET /cart` — Get shopping cart
- `POST /cart/add` — Add item to cart
- `POST /payment/process` — Process payment
- `GET /invoices/{id}` — Invoice details

**Confidence Indicators:**

- ✅ High: Controller named `PaymentController`, `OrderController`, `CheckoutController`
- ✅ High: Methods: `checkout()`, `processPayment()`, `getCart()`, `applyCoupon()`
- ✅ High: Fields: `total_amount`, `payment_method`, `transaction_id`

---

## Search & Discovery

**Keywords:** `search`, `filter`, `query`, `catalog`, `browse`, `discover`, `recommend`

**API Examples:**

- `GET /search` — Full-text search
- `GET /products/search` — Product search
- `GET /products/filter` — Filtered results
- `GET /recommendations` — Personalized recommendations
- `GET /categories` — Browse categories

**Confidence Indicators:**

- ✅ High: Methods: `search()`, `filter()`, `query()`
- ✅ High: Query params: `q`, `query`, `filters`, `sort`, `limit`
- ✅ High: Response includes ranking/relevance scores

---

## Notification & Messaging

**Keywords:** `notification`, `message`, `alert`, `push`, `sms`, `email`, `alert`, `event`

**API Examples:**

- `GET /notifications` — Get user notifications
- `POST /notifications/mark-read` — Mark notification as read
- `POST /messages/send` — Send message
- `GET /alerts` — User alerts
- `POST /push/send` — Send push notification

**Confidence Indicators:**

- ✅ High: Controller named `NotificationController`, `AlertController`
- ✅ High: Methods: `getNotifications()`, `markAsRead()`, `sendAlert()`
- ✅ High: Fields: `read`, `timestamp`, `type`, `priority`

---

## Admin & Management

**Keywords:** `admin`, `dashboard`, `manage`, `report`, `analytics`, `monitor`, `system`, `health`

**API Examples:**

- `GET /admin/dashboard` — Admin dashboard
- `GET /admin/users` — Manage users
- `GET /analytics/metrics` — Analytics metrics
- `GET /health` — System health check
- `GET /logs` — System logs

**Confidence Indicators:**

- ✅ High: Middleware: `admin`, `isAdmin`, `superuser`
- ✅ High: Routes prefixed with `/admin/`
- ✅ High: Methods: `getDashboard()`, `getMetrics()`, `getSystemHealth()`

---

## Internal & Infrastructure

**Keywords:** `internal`, `health`, `status`, `info`, `version`, `metrics`, `debug`, `webhook`

**API Examples:**

- `GET /health` — Health check
- `GET /status` — System status
- `GET /version` — API version
- `POST /webhooks/github` — Webhook receiver
- `GET /metrics` — Application metrics

**Confidence Indicators:**

- ✅ High: Routes not in public scope (internal-only)
- ✅ High: Methods: `getHealth()`, `getStatus()`, `getVersion()`
- ✅ High: No authentication required or admin-only

---

## Default/Unknown

When API doesn't fit clear domain:

- Mark with `⚠️ Low Confidence`
- Flag for manual review
- Default to **Generic** or **API** domain
- Include in coverage dashboard

---

## Classification Rules

1. **Controller Name First:** If controller name clearly indicates domain (e.g., `CustomerController` → Customer), use that
2. **Route Path Second:** If route starts with domain keyword (e.g., `/auth/login` → Authentication), use that
3. **Method Name Third:** If method name is clear (e.g., `forgotPassword()` → Password Management), use that
4. **Middleware Last:** If middleware indicates restriction (e.g., `admin` → Admin), use that
5. **Request/Response Fields:** If schema contains domain-specific fields, use that
6. **Default:** If no clear indicators, mark as **Low Confidence** and flag for review

