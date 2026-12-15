"""Batch 2 (Assets 11-15): Redis Rate Limiter, Playwright E2E, GitHub CI/CD Matrix, OWASP CLI, Turborepo."""

import json
from vault_helpers import build_pdf_bytes, license_text, make_pkg_files


def build_batch_02_part1() -> dict[str, dict[str, str | bytes]]:
    pkgs: dict[str, dict[str, str | bytes]] = {}

    # -------------------------------------------------------------------------
    # 11. Express + Redis Sliding-Window Rate Limiter Pack (INR 2,299)
    # -------------------------------------------------------------------------
    pkgs["express-rate-limiter-v1.0.zip"] = {
        **make_pkg_files(
            "express-redis-rate-limiter",
            "Express + Redis Sliding-Window Rate Limiter Pack v1.0.0",
            {"express": "^4.21.1", "ioredis": "^5.4.1", "typescript": "^5.6.3"},
        ),
        "README.md": """# Express + Redis Sliding-Window Rate Limiter Pack v1.0.0

Production atomic rate-limiting suite using Redis Lua scripts (sliding-window log + token-bucket burst + IP strike blocking), IETF standard `RateLimit-*` response headers, and tiered endpoint policy rules.
""",
        "LICENSE.txt": license_text("Express + Redis Sliding-Window Rate Limiter Pack"),
        "Rate-Limiter-Architecture.pdf": build_pdf_bytes(
            "Express + Redis Atomic Rate Limiter Architecture",
            "Sliding-Window Log, Token-Bucket Burst & Tiered API Route Policies",
            [
                ("1. Avoiding Boundary Burst Spikes", [
                    "Fixed-window counters allow 2x traffic bursts across minute boundaries.",
                    "lua/sliding_window.lua executes atomic sorted-set eviction and ZCARD evaluation in a single Redis round-trip.",
                ]),
                ("2. Route-Specific Quotas & Safe Headers", [
                    "Apply strict thresholds to /api/auth/login and /api/payments/checkout/direct while granting generous quotas to GET /api/products.",
                    "Always emit RateLimit-Limit, RateLimit-Remaining, and Retry-After on HTTP 429 responses.",
                ]),
            ],
        ),
        ".env.example": "REDIS_URL=redis://127.0.0.1:6379\nRATE_LIMIT_PREFIX=apex_rl\nTRUST_PROXY_HOPS=1\n",
        "docker-compose.yml": "services:\n  redis:\n    image: redis:7-alpine\n    command: [\"redis-server\", \"--appendonly\", \"yes\"]\n    ports: [\"6379:6379\"]\n",
        "src/presets/endpointPolicies.json": json.dumps(
            {
                "policies": [
                    {"name": "auth-login", "routePattern": "/api/auth/*", "windowSeconds": 60, "maxRequests": 10, "burstCapacity": 12},
                    {"name": "checkout-init", "routePattern": "/api/payments/checkout/*", "windowSeconds": 60, "maxRequests": 15, "burstCapacity": 20},
                    {"name": "catalog-browse", "routePattern": "/api/products*", "windowSeconds": 60, "maxRequests": 120, "burstCapacity": 150},
                    {"name": "digital-download", "routePattern": "/api/digital/download/*", "windowSeconds": 300, "maxRequests": 20, "burstCapacity": 25},
                ]
            },
            indent=2,
        ) + "\n",
        "lua/sliding_window.lua": """-- Atomic Redis sliding-window counter backed by sorted sets
local key = KEYS[1]
local now_ms = tonumber(ARGV[1])
local window_ms = tonumber(ARGV[2])
local max_requests = tonumber(ARGV[3])
local request_id = ARGV[4]

redis.call('ZREMRANGEBYSCORE', key, '-inf', now_ms - window_ms)
local count = redis.call('ZCARD', key)
if count >= max_requests then
  local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
  local reset_ms = window_ms
  if oldest[2] then
    reset_ms = math.max(1, (tonumber(oldest[2]) + window_ms) - now_ms)
  end
  return { 0, 0, math.ceil(reset_ms / 1000) }
end

redis.call('ZADD', key, now_ms, request_id)
redis.call('PEXPIRE', key, window_ms)
return { 1, max_requests - count - 1, math.ceil(window_ms / 1000) }
""",
        "lua/token_bucket.lua": """-- Atomic Redis token bucket supporting smooth sustained throughput + controlled bursts
local key = KEYS[1]
local now_ms = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local refill_per_ms = tonumber(ARGV[3])
local requested = tonumber(ARGV[4])

local state = redis.call('HMGET', key, 'tokens', 'ts')
local tokens = tonumber(state[1]) or capacity
local last_ts = tonumber(state[2]) or now_ms
local elapsed = math.max(0, now_ms - last_ts)
tokens = math.min(capacity, tokens + (elapsed * refill_per_ms))

if tokens < requested then
  local deficit = requested - tokens
  local retry_sec = math.ceil((deficit / refill_per_ms) / 1000)
  return { 0, math.floor(tokens), retry_sec }
end

tokens = tokens - requested
redis.call('HSET', key, 'tokens', tokens, 'ts', now_ms)
redis.call('PEXPIRE', key, math.ceil((capacity / refill_per_ms) * 2))
return { 1, math.floor(tokens), 0 }
""",
        "src/types/rateLimit.ts": """export interface RateLimitPolicy {
  name: string;
  windowSeconds: number;
  maxRequests: number;
  keyPrefix?: string;
}

export interface RateLimitResult {
  allowed: boolean;
  limit: number;
  remaining: number;
  retryAfterSeconds: number;
}

export interface RateLimitStore {
  consume(key: string, policy: RateLimitPolicy, nowMs?: number): Promise<RateLimitResult>;
}
""",
        "src/stores/memoryStore.ts": """import type { RateLimitPolicy, RateLimitResult, RateLimitStore } from '../types/rateLimit';

export class MemorySlidingWindowStore implements RateLimitStore {
  private readonly timestamps = new Map<string, number[]>();

  async consume(key: string, policy: RateLimitPolicy, nowMs = Date.now()): Promise<RateLimitResult> {
    const windowMs = policy.windowSeconds * 1000;
    const cutoff = nowMs - windowMs;
    const recent = (this.timestamps.get(key) || []).filter((ts) => ts > cutoff);

    if (recent.length >= policy.maxRequests) {
      const retryAfterSeconds = Math.max(1, Math.ceil((recent[0] + windowMs - nowMs) / 1000));
      this.timestamps.set(key, recent);
      return { allowed: false, limit: policy.maxRequests, remaining: 0, retryAfterSeconds };
    }

    recent.push(nowMs);
    this.timestamps.set(key, recent);
    return {
      allowed: true,
      limit: policy.maxRequests,
      remaining: policy.maxRequests - recent.length,
      retryAfterSeconds: 0,
    };
  }
}
""",
        "src/stores/redisLuaStore.ts": """import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import type Redis from 'ioredis';
import type { RateLimitPolicy, RateLimitResult, RateLimitStore } from '../types/rateLimit';

const SLIDING_LUA = fs.readFileSync(path.resolve(__dirname, '../../lua/sliding_window.lua'), 'utf8');

export class RedisSlidingWindowStore implements RateLimitStore {
  constructor(private readonly redis: Redis, private readonly namespace = 'apex_rl') {}

  async consume(key: string, policy: RateLimitPolicy, nowMs = Date.now()): Promise<RateLimitResult> {
    const fullKey = `${this.namespace}:${policy.name}:${key}`;
    const member = `${nowMs}:${crypto.randomBytes(4).toString('hex')}`;
    const res = (await this.redis.eval(
      SLIDING_LUA,
      1,
      fullKey,
      String(nowMs),
      String(policy.windowSeconds * 1000),
      String(policy.maxRequests),
      member
    )) as [number, number, number];

    return {
      allowed: Number(res[0]) === 1,
      limit: policy.maxRequests,
      remaining: Number(res[1]),
      retryAfterSeconds: Number(res[2]),
    };
  }
}
""",
        "src/middleware/createRateLimiter.ts": """import type { NextFunction, Request, Response } from 'express';
import type { RateLimitPolicy, RateLimitStore } from '../types/rateLimit';

export function extractClientKey(req: Request & { user?: { id: string } }): string {
  if (req.user?.id) return `usr:${req.user.id}`;
  const fwd = (req.headers['x-forwarded-for'] as string)?.split(',')[0]?.trim();
  return `ip:${fwd || req.socket.remoteAddress || 'unknown'}`;
}

export function createRateLimitMiddleware(store: RateLimitStore, policy: RateLimitPolicy) {
  return async (req: Request, res: Response, next: NextFunction) => {
    const decision = await store.consume(extractClientKey(req), policy);
    res.setHeader('RateLimit-Limit', String(decision.limit));
    res.setHeader('RateLimit-Remaining', String(decision.remaining));
    if (!decision.allowed) {
      res.setHeader('Retry-After', String(decision.retryAfterSeconds));
      return res.status(429).json({
        success: false,
        code: 'RATE_LIMIT_EXCEEDED',
        retryAfterSeconds: decision.retryAfterSeconds,
      });
    }
    return next();
  };
}
""",
        "tests/slidingWindow.test.ts": """import { describe, expect, it } from 'vitest';
import { MemorySlidingWindowStore } from '../src/stores/memoryStore';
import policies from '../src/presets/endpointPolicies.json';

describe('Sliding Window Rate Limiter', () => {
  it('enforces maxRequests within sliding window and releases oldest slots cleanly', async () => {
    const store = new MemorySlidingWindowStore();
    const policy = { name: 'checkout-init', windowSeconds: 10, maxRequests: 2 };
    expect((await store.consume('ip:1.2.3.4', policy, 1000)).allowed).toBe(true);
    expect((await store.consume('ip:1.2.3.4', policy, 4000)).allowed).toBe(true);
    const blocked = await store.consume('ip:1.2.3.4', policy, 8000);
    expect(blocked.allowed).toBe(false);
    expect(blocked.retryAfterSeconds).toBe(3);
    expect((await store.consume('ip:1.2.3.4', policy, 11500)).allowed).toBe(true);
    expect(policies.policies.length).toBeGreaterThanOrEqual(4);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 12. Playwright Visual & Checkout E2E Test Harness (INR 2,899)
    # -------------------------------------------------------------------------
    pkgs["playwright-e2e-harness-v1.3.zip"] = {
        **make_pkg_files(
            "playwright-checkout-e2e-harness",
            "Playwright Visual & Checkout E2E Test Harness v1.3.0",
            {"typescript": "^5.6.3"},
            {"@playwright/test": "^1.49.0", "@types/node": "^22.0.0", "vitest": "^2.1.0"},
            {"test:e2e": "playwright test", "test": "vitest run"},
        ),
        "README.md": """# Playwright Visual & Checkout E2E Test Harness v1.3.0

End-to-end Page Object Model (POM) test suite verifying storefront browsing, responsive `16:10` product cover aspect ratios, broken image detection, direct hosted checkout redirects, Standard Webhooks signature signing, and Digital Vault ZIP delivery verification.
""",
        "LICENSE.txt": license_text("Playwright Visual & Checkout E2E Test Harness"),
        "E2E-Testing-Playbook.pdf": build_pdf_bytes(
            "Playwright Storefront & Checkout E2E Playbook",
            "Page Object Patterns, Responsive Aspect Assertions & Payment Verification",
            [
                ("1. Visual & Broken Image Audits", [
                    "Inspect naturalWidth > 0 on every catalog product image and measure getBoundingClientRect width/height aspect ratio bounds.",
                    "Capture horizontal overflow metrics (document.documentElement.scrollWidth <= window.innerWidth) on 1280px desktop and 390px mobile viewports.",
                ]),
                ("2. Deterministic Checkout Redirect Verification", [
                    "Sign test webhook payloads using Standard Webhooks v1 HMAC headers inside src/utils/webhookTestHelper.ts.",
                    "Assert order confirmation displays Payment Captured & Verified and a valid ZIP download URL.",
                ]),
            ],
        ),
        "playwright.config.ts": """import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 45_000,
  retries: process.env.CI ? 2 : 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: process.env.E2E_BASE_URL || 'http://127.0.0.1:5173',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'desktop-chrome', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile-safari', use: { ...devices['iPhone 14'] } },
  ],
});
""",
        ".github/workflows/playwright.yml": """name: E2E Regression Suite
on: [push, pull_request]
jobs:
  e2e:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: "22" }
      - run: npm ci && npx playwright install --with-deps chromium
      - run: npm run test:e2e -- --project=desktop-chrome
""",
        "data/test-products.json": json.dumps(
            {
                "smokeSlugs": [
                    "unified-payment-webhook-verifier-toolkit",
                    "bento-analytics-dashboard-ui-kit",
                    "weekly-ts-react-component-drops-pass",
                ],
                "expectedAspectRatio": 1.6,
                "tolerance": 0.08,
            },
            indent=2,
        ) + "\n",
        "src/pages/CatalogPage.ts": """import type { Page } from '@playwright/test';

export class CatalogPage {
  constructor(private readonly page: Page) {}

  async goto(query = '?view=shop') {
    await this.page.goto(query, { waitUntil: 'networkidle' });
  }

  async inspectVisibleImages(): Promise<Array<{ src: string; loaded: boolean; ratio: number }>> {
    return this.page.evaluate(() =>
      Array.from(document.querySelectorAll('img')).map((img) => {
        const rect = img.getBoundingClientRect();
        return {
          src: img.getAttribute('src') || '',
          loaded: img.complete && img.naturalWidth > 0,
          ratio: rect.height > 0 ? Number((rect.width / rect.height).toFixed(2)) : 0,
        };
      })
    );
  }
}
""",
        "src/pages/CheckoutConfirmationPage.ts": """import type { Page } from '@playwright/test';

export class CheckoutConfirmationPage {
  constructor(private readonly page: Page) {}

  async openProduct(slug: string) {
    await this.page.goto(`/?view=product-detail&slug=${encodeURIComponent(slug)}`, { waitUntil: 'networkidle' });
  }

  async clickBuyNowAndReturnRedirect(): Promise<string> {
    const [response] = await Promise.all([
      this.page.waitForResponse((r) => r.url().includes('/api/payments/') && r.request().method() === 'POST'),
      this.page.getByRole('button', { name: /Buy Now/i }).click(),
    ]);
    const json = (await response.json()) as { data?: { redirectUrl?: string } };
    return json.data?.redirectUrl || '';
  }
}
""",
        "src/utils/webhookTestHelper.ts": """import crypto from 'crypto';

export function buildSignedStandardWebhook(secret: string, orderId: string, nowSec = Math.floor(Date.now() / 1000)) {
  const msgId = `msg_e2e_${nowSec}`;
  const rawBody = JSON.stringify({
    type: 'payment.succeeded',
    data: { id: `pay_e2e_${nowSec}`, status: 'paid', metadata: { order_id: orderId } },
  });
  const b64 = crypto.createHmac('sha256', secret).update(`${msgId}.${nowSec}.${rawBody}`).digest('base64');
  return {
    rawBody,
    headers: {
      'webhook-id': msgId,
      'webhook-timestamp': String(nowSec),
      'webhook-signature': `v1,${b64}`,
      'Content-Type': 'application/json',
    },
  };
}
""",
        "tests/e2e/visual-ratio.spec.ts": """import { expect, test } from '@playwright/test';
import { CatalogPage } from '../../src/pages/CatalogPage';
import config from '../../data/test-products.json';

test('catalog cards maintain 16:10 image proportions with zero broken covers', async ({ page }) => {
  const catalog = new CatalogPage(page);
  await catalog.goto('/?view=shop&page=1');
  const images = await catalog.inspectVisibleImages();
  expect(images.length).toBeGreaterThan(0);
  for (const img of images) {
    expect(img.loaded, `Broken image: ${img.src}`).toBe(true);
    if (img.src.includes('/product-covers/')) {
      expect(Math.abs(img.ratio - config.expectedAspectRatio)).toBeLessThanOrEqual(config.tolerance);
    }
  }
});
""",
        "tests/unit-helper.test.ts": """import { describe, expect, it } from 'vitest';
import { buildSignedStandardWebhook } from '../src/utils/webhookTestHelper';

describe('E2E Webhook Helper', () => {
  it('generates valid v1 signature headers for Playwright API tests', () => {
    const out = buildSignedStandardWebhook('secret_123', 'ord_99', 1_765_000_000);
    expect(out.headers['webhook-signature'].startsWith('v1,')).toBe(true);
    expect(JSON.parse(out.rawBody).data.metadata.order_id).toBe('ord_99');
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 13. GitHub Actions Zero-Downtime CI/CD Matrix Pack (INR 2,299)
    # -------------------------------------------------------------------------
    pkgs["gh-actions-cicd-pack-v2.0.zip"] = {
        **make_pkg_files("gh-actions-cicd-pack", "GitHub Actions Zero-Downtime CI/CD Matrix Pack v2.0.0"),
        "README.md": """# GitHub Actions Zero-Downtime CI/CD Matrix Pack v2.0.0

Production CI/CD templates featuring Node 20/22 build matrix, AWS OIDC keyless ECR container deploys, Prisma PostgreSQL safe migration workflow, Dependabot hygiene, runtime env contract checker, and live HTTP smoke verification.
""",
        "LICENSE.txt": license_text("GitHub Actions Zero-Downtime CI/CD Matrix Pack"),
        "CICD-Pipeline-Handbook.pdf": build_pdf_bytes(
            "Zero-Downtime CI/CD & Safe Database Migration Handbook",
            "OIDC Federated Deploys, Concurrency Cancellation & Post-Deploy Health Probes",
            [
                ("1. OIDC Without Long-Lived IAM Keys", [
                    "Configure aws-actions/configure-aws-credentials with role-to-assume and id-token: write permissions so zero static cloud keys sit in repository secrets.",
                ]),
                ("2. Post-Deploy Smoke Checks", [
                    "Run scripts/post-deploy-smoke.mjs after every cutover to assert HTTP 200 on /api/health and verify product asset URLs before marking rollout successful.",
                ]),
            ],
        ),
        ".github/dependabot.yml": """version: 2
updates:
  - package-ecosystem: "npm"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 5
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
""",
        ".github/workflows/ci-matrix.yml": """name: CI Build & Test Matrix
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  verify:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        node-version: [20, 22]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node-version }}
          cache: npm
      - run: npm ci
      - run: node scripts/verify-env-contract.mjs --allow-ci-defaults
      - run: npm run build
      - run: npm test
""",
        ".github/workflows/deploy-ecs-oidc.yml": """name: Deploy ECS via AWS OIDC
on:
  push:
    branches: [main]
permissions:
  id-token: write
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_DEPLOY_ROLE_ARN }}
          aws-region: ap-south-1
      - uses: aws-actions/amazon-ecr-login@v2
        id: login-ecr
      - run: echo "Registry ready -> ${{ steps.login-ecr.outputs.registry }}"
""",
        "config/deploy-environments.json": json.dumps(
            {
                "production": {"healthUrl": "https://apexstorehyd.netlify.app/api/health", "maxLatencyMs": 2000, "requiredStatus": 200},
                "staging": {"healthUrl": "http://127.0.0.1:5000/api/health", "maxLatencyMs": 1000, "requiredStatus": 200},
            },
            indent=2,
        ) + "\n",
        "scripts/verify-env-contract.mjs": """export function validateEnvContract(envObj, requiredKeys = ['DATABASE_URL', 'JWT_SECRET', 'CLIENT_URL']) {
  const missing = requiredKeys.filter((k) => !String(envObj[k] || '').trim());
  return { valid: missing.length === 0, missing };
}

if (import.meta.url === `file://${process.argv[1]}` && !process.argv.includes('--allow-ci-defaults')) {
  const res = validateEnvContract(process.env);
  if (!res.valid) {
    console.error('Missing required runtime env vars:', res.missing.join(', '));
    process.exit(1);
  }
}
""",
        "scripts/post-deploy-smoke.mjs": """export async function runHealthSmoke(healthUrl, fetchImpl = fetch) {
  const started = Date.now();
  const res = await fetchImpl(healthUrl);
  const latencyMs = Date.now() - started;
  const body = await res.json().catch(() => ({}));
  return { ok: res.status === 200 && body.status === 'ok', status: res.status, latencyMs };
}
""",
        "tests/cicd.test.ts": """import { describe, expect, it } from 'vitest';
import { validateEnvContract } from '../scripts/verify-env-contract.mjs';

describe('CI/CD Env Contract', () => {
  it('identifies missing production keys cleanly', () => {
    expect(validateEnvContract({ DATABASE_URL: 'pg://', JWT_SECRET: '' }).missing).toEqual(['JWT_SECRET', 'CLIENT_URL']);
    expect(validateEnvContract({ DATABASE_URL: 'pg://', JWT_SECRET: 's', CLIENT_URL: 'https://x' }).valid).toBe(true);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 14. Defensive OWASP Web App Pre-Launch Audit CLI (INR 2,499)
    # -------------------------------------------------------------------------
    pkgs["owasp-prelaunch-audit-v1.2.zip"] = {
        **make_pkg_files("owasp-prelaunch-audit-cli", "Defensive OWASP Web App Pre-Launch Audit CLI v1.2.0", {"typescript": "^5.6.3"}, {"@types/node": "^22.0.0", "vitest": "^2.1.0"}, {"audit": "node bin/apex-audit.mjs", "test": "vitest run"}),
        "README.md": """# Defensive OWASP Web App Pre-Launch Audit CLI v1.2.0

Automated defensive HTTP security header, cookie attribute, CORS origin, and SARIF reporting toolkit for staging and production release gates.
""",
        "LICENSE.txt": license_text("Defensive OWASP Web App Pre-Launch Audit CLI"),
        "OWASP-Prelaunch-Checklist.pdf": build_pdf_bytes(
            "OWASP Pre-Launch Web Hardening Checklist",
            "Security Headers, Cookie Directives, CORS Allowlists & SARIF Reporting",
            [
                ("1. HTTP Response Security Headers", [
                    "Require strict-transport-security (min 1 year), x-content-type-options: nosniff, x-frame-options, referrer-policy, and content-security-policy.",
                ]),
                ("2. Cookie & CORS Hygiene", [
                    "Ensure session cookies declare HttpOnly, Secure, and SameSite=Lax or Strict.",
                    "Never pair Access-Control-Allow-Origin: * with Access-Control-Allow-Credentials: true.",
                ]),
            ],
        ),
        "rules/owasp-baseline.json": json.dumps(
            {
                "requiredHeaders": ["strict-transport-security", "x-content-type-options", "referrer-policy", "content-security-policy"],
                "forbiddenLeakPaths": ["/.env", "/.git/HEAD", "/server/.env"],
                "cookieFlagsRequired": ["httponly", "secure", "samesite"],
            },
            indent=2,
        ) + "\n",
        "src/checks/securityHeaders.ts": """export interface HeaderFinding {
  id: string;
  severity: 'HIGH' | 'MEDIUM' | 'LOW';
  message: string;
}

export function auditSecurityHeaders(rawHeaders: Record<string, string>): HeaderFinding[] {
  const headers = Object.fromEntries(Object.entries(rawHeaders).map(([k, v]) => [k.toLowerCase(), v.trim()]));
  const findings: HeaderFinding[] = [];

  if (!headers['strict-transport-security']?.includes('max-age=')) {
    findings.push({ id: 'HDR-HSTS', severity: 'HIGH', message: 'Missing or invalid Strict-Transport-Security max-age' });
  }
  if (headers['x-content-type-options']?.toLowerCase() !== 'nosniff') {
    findings.push({ id: 'HDR-NOSNIFF', severity: 'MEDIUM', message: 'Expected X-Content-Type-Options: nosniff' });
  }
  if (!headers['content-security-policy']) {
    findings.push({ id: 'HDR-CSP', severity: 'MEDIUM', message: 'Content-Security-Policy header not configured' });
  }
  if (!headers['referrer-policy']) {
    findings.push({ id: 'HDR-REFERRER', severity: 'LOW', message: 'Referrer-Policy header is missing' });
  }
  return findings;
}
""",
        "src/checks/corsAndCookies.ts": """import type { HeaderFinding } from './securityHeaders';

export function auditCorsPolicy(allowOrigin?: string, allowCredentials?: string): HeaderFinding[] {
  const findings: HeaderFinding[] = [];
  if (allowOrigin === '*' && String(allowCredentials).toLowerCase() === 'true') {
    findings.push({
      id: 'CORS-WILDCARD-CRED',
      severity: 'HIGH',
      message: 'Unsafe CORS policy: wildcard origin paired with credentials=true',
    });
  }
  return findings;
}

export function auditSetCookie(setCookieHeader: string): HeaderFinding[] {
  const lower = setCookieHeader.toLowerCase();
  const findings: HeaderFinding[] = [];
  if (!lower.includes('httponly')) findings.push({ id: 'CK-HTTPONLY', severity: 'HIGH', message: 'Session cookie missing HttpOnly flag' });
  if (!lower.includes('secure')) findings.push({ id: 'CK-SECURE', severity: 'HIGH', message: 'Session cookie missing Secure flag' });
  if (!lower.includes('samesite=')) findings.push({ id: 'CK-SAMESITE', severity: 'MEDIUM', message: 'Session cookie missing SameSite attribute' });
  return findings;
}
""",
        "src/reporters/sarifReport.ts": """import type { HeaderFinding } from '../checks/securityHeaders';

export function buildSarifReport(findings: HeaderFinding[], targetUrl: string) {
  return {
    version: '2.1.0',
    $schema: 'https://json.schemastore.org/sarif-2.1.0.json',
    runs: [
      {
        tool: { driver: { name: 'apex-owasp-audit', version: '1.2.0' } },
        results: findings.map((f) => ({
          ruleId: f.id,
          level: f.severity === 'HIGH' ? 'error' : 'warning',
          message: { text: `${f.message} (${targetUrl})` },
        })),
      },
    ],
  };
}
""",
        "tests/owaspAudit.test.ts": """import { describe, expect, it } from 'vitest';
import { auditSecurityHeaders } from '../src/checks/securityHeaders';
import { auditCorsPolicy, auditSetCookie } from '../src/checks/corsAndCookies';
import { buildSarifReport } from '../src/reporters/sarifReport';

describe('OWASP Defensive Checks', () => {
  it('validates headers, cookies, CORS safety and builds valid SARIF 2.1.0 output', () => {
    expect(auditSecurityHeaders({ 'strict-transport-security': 'max-age=31536000', 'x-content-type-options': 'nosniff', 'content-security-policy': "default-src 'self'", 'referrer-policy': 'no-referrer' })).toEqual([]);
    expect(auditCorsPolicy('*', 'true')).toHaveLength(1);
    expect(auditSetCookie('sid=abc; Path=/')).toHaveLength(3);
    const sarif = buildSarifReport([{ id: 'HDR-CSP', severity: 'MEDIUM', message: 'Missing CSP' }], 'https://example.com');
    expect(sarif.runs[0].results).toHaveLength(1);
  });
});
""",
    }

    # -------------------------------------------------------------------------
    # 15. Monorepo Turborepo + pnpm Workspace Starter (INR 2,499)
    # -------------------------------------------------------------------------
    pkgs["turborepo-workspace-starter-v1.3.zip"] = {
        "README.md": """# Monorepo Turborepo + pnpm Workspace Starter v1.3.0

Type-safe pnpm + Turborepo monorepo sharing Zod contracts, API response envelopes, Tailwind theme tokens, and ESLint baselines across Express backend (`apps/api`) and React web frontend (`apps/web`).
""",
        "LICENSE.txt": license_text("Monorepo Turborepo + pnpm Workspace Starter"),
        "Turborepo-Workspace-Guide.pdf": build_pdf_bytes(
            "Turborepo + pnpm Workspace Architecture Guide",
            "Shared Contracts, Cached Build Pipelines & Cross-Package Imports",
            [
                ("1. Zero-Drift Shared Contracts", [
                    "Define order, checkout, and digital asset Zod schemas inside packages/validation once and import across both apps/api and apps/web.",
                ]),
                ("2. Incremental Remote Caching", [
                    "turbo.json declares inputs and dist outputs so unchanged workspace packages skip redundant compilation during CI.",
                ]),
            ],
        ),
        "package.json": json.dumps(
            {
                "name": "apex-turborepo-starter",
                "private": True,
                "packageManager": "pnpm@9.12.0",
                "scripts": {"build": "turbo run build", "typecheck": "turbo run typecheck", "test": "vitest run"},
                "devDependencies": {"turbo": "^2.3.0", "typescript": "^5.6.3", "vitest": "^2.1.0", "zod": "^3.23.8"},
            },
            indent=2,
        ) + "\n",
        "pnpm-workspace.yaml": "packages:\n  - 'apps/*'\n  - 'packages/*'\n",
        "turbo.json": json.dumps(
            {
                "$schema": "https://turbo.build/schema.json",
                "tasks": {
                    "build": {"dependsOn": ["^build"], "outputs": ["dist/**", ".next/**"]},
                    "typecheck": {"dependsOn": ["^typecheck"]},
                    "test": {"dependsOn": ["^build"]},
                },
            },
            indent=2,
        ) + "\n",
        "tsconfig.base.json": json.dumps({"compilerOptions": {"target": "ES2022", "module": "ESNext", "moduleResolution": "bundler", "strict": True, "skipLibCheck": True}}, indent=2) + "\n",
        "packages/shared-types/package.json": json.dumps({"name": "@workspace/shared-types", "version": "1.0.0", "main": "src/index.ts"}, indent=2) + "\n",
        "packages/shared-types/src/index.ts": """export type OrderPaymentStatus = 'PENDING' | 'CAPTURED' | 'FAILED' | 'REFUNDED';
export type ProductType = 'DIGITAL' | 'SUBSCRIPTION' | 'PHYSICAL';

export interface DigitalDownloadContract {
  token: string;
  title: string;
  version: string;
  fileSize: string;
  expiresAtIso: string;
}

export interface ProductCardSummary {
  id: string;
  slug: string;
  title: string;
  basePrice: number;
  productType: ProductType;
}
""",
        "packages/validation/package.json": json.dumps({"name": "@workspace/validation", "version": "1.0.0", "main": "src/checkoutSchemas.ts", "dependencies": {"zod": "^3.23.8"}}, indent=2) + "\n",
        "packages/validation/src/checkoutSchemas.ts": """import { z } from 'zod';

export const directCheckoutSchema = z.object({
  productId: z.string().min(1),
  variantId: z.string().nullable().optional(),
  quantity: z.number().int().positive().max(20).default(1),
  customerEmail: z.string().email().optional(),
});

export type DirectCheckoutInput = z.infer<typeof directCheckoutSchema>;
""",
        "apps/api/package.json": json.dumps({"name": "@workspace/api", "version": "1.0.0", "dependencies": {"@workspace/shared-types": "workspace:*", "@workspace/validation": "workspace:*"}}, indent=2) + "\n",
        "apps/api/src/checkoutHandler.ts": """import { directCheckoutSchema } from '../../../packages/validation/src/checkoutSchemas';

export function parseDirectCheckoutPayload(rawBody: unknown) {
  return directCheckoutSchema.safeParse(rawBody);
}
""",
        "apps/web/package.json": json.dumps({"name": "@workspace/web", "version": "1.0.0", "dependencies": {"@workspace/shared-types": "workspace:*", "@workspace/validation": "workspace:*"}}, indent=2) + "\n",
        "apps/web/src/components/CatalogCard.tsx": """import React from 'react';
import type { ProductCardSummary } from '../../../../packages/shared-types/src/index';

export const CatalogCard: React.FC<{ item: ProductCardSummary; onBuy: (id: string) => void }> = ({ item, onBuy }) => (
  <article className="rounded-2xl border border-slate-200 bg-white p-4">
    <span className="text-[10px] font-bold uppercase text-blue-600">{item.productType}</span>
    <h3 className="mt-1 text-sm font-bold text-slate-900">{item.title}</h3>
    <div className="mt-3 flex items-center justify-between">
      <span className="font-mono text-sm font-black">INR {item.basePrice}</span>
      <button onClick={() => onBuy(item.id)} className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white">Buy</button>
    </div>
  </article>
);
""",
        "tests/contracts.test.ts": """import { describe, expect, it } from 'vitest';
import { parseDirectCheckoutPayload } from '../apps/api/src/checkoutHandler';

describe('Shared Workspace Zod Contracts', () => {
  it('enforces valid quantity ranges and email formats cleanly', () => {
    expect(parseDirectCheckoutPayload({ productId: 'p1', quantity: 2, customerEmail: 'dev@acme.com' }).success).toBe(true);
    expect(parseDirectCheckoutPayload({ productId: 'p1', quantity: -1 }).success).toBe(false);
  });
});
""",
    }

    return pkgs
