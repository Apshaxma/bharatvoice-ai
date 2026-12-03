# Dependency security audit

| Candidate package | Advisory | Execution path | Patch target | Final scan |
|---|---|---|---|---|
| @auth/core 0.37.4 | [GHSA-7rqj-j65f-68wh](https://github.com/advisories/GHSA-7rqj-j65f-68wh) (critical) | Convex Auth hosted peer | 0.41.3 | Open |
| @auth/core 0.37.4 | [GHSA-xmf8-cvqr-rfgj](https://github.com/advisories/GHSA-xmf8-cvqr-rfgj) (high) | Convex Auth hosted peer | 0.41.3 | Open |
| @convex-dev/auth 0.0.90 | [GHSA-c3rg-jwq9-3233](https://github.com/advisories/GHSA-c3rg-jwq9-3233) (high) | Direct hosted authentication | 0.0.95 | Cleared |
| brace-expansion 1.1.15, 5.1.2 | [GHSA-mh99-v99m-4gvg](https://github.com/advisories/GHSA-mh99-v99m-4gvg) (high) | Lint glob expansion | 1.1.17 | Open |
| brace-expansion 1.1.15, 5.1.2 | [GHSA-rgw5-rvv9-x895](https://github.com/advisories/GHSA-rgw5-rvv9-x895) (high) | Lint glob expansion | 1.1.17 | Open |
| brace-expansion 1.1.15, 5.1.2 | [GHSA-3jxr-9vmj-r5cp](https://github.com/advisories/GHSA-3jxr-9vmj-r5cp) (high) | Lint glob expansion | 1.1.17 | Open |
| brace-expansion 1.1.15, 5.1.2 | [GHSA-6j4f-fj2g-mc7p](https://github.com/advisories/GHSA-6j4f-fj2g-mc7p) (high) | Lint glob expansion | 1.1.17 | Open |
| brace-expansion 1.1.15, 5.1.2 | [GHSA-qhr7-859c-m2p7](https://github.com/advisories/GHSA-qhr7-859c-m2p7) (high) | Lint glob expansion | 1.1.17 | Open |
| browserslist 4.28.4 | [GHSA-c83g-rgw3-j3cx](https://github.com/advisories/GHSA-c83g-rgw3-j3cx) (high) | Babel targets | 4.29.6 | Cleared |
| browserslist 4.28.4 | [GHSA-73wf-gq98-2v4g](https://github.com/advisories/GHSA-73wf-gq98-2v4g) (high) | Babel targets | 4.29.6 | Cleared |
| cross-spawn 7.0.6 | [GHSA-ghv9-86vm-4v8m](https://github.com/advisories/GHSA-ghv9-86vm-4v8m) (critical) | Windows lint process launch | 7.1.0 | Cleared |
| nanoid 3.3.15 | [GHSA-28wg-ghj8-5hjv](https://github.com/advisories/GHSA-28wg-ghj8-5hjv) (high) | PostCSS build helper | 3.3.18 | Cleared |
| nanoid 3.3.15 | [GHSA-2v37-7h3g-55p8](https://github.com/advisories/GHSA-2v37-7h3g-55p8) (high) | PostCSS build helper | 3.3.18 | Cleared |
| postcss 8.5.16 | [GHSA-r28c-9q8g-f849](https://github.com/advisories/GHSA-r28c-9q8g-f849) (high) | CSS build | 8.5.34 | Cleared |
| source-map-js 1.2.1 | [GHSA-68fv-2mgg-jv7q](https://github.com/advisories/GHSA-68fv-2mgg-jv7q) (high) | Build source maps | 1.2.2 | Cleared |
| ws 8.21.0 | [GHSA-37g9-w4hg-h9qr](https://github.com/advisories/GHSA-37g9-w4hg-h9qr) (high) | Convex Node WebSocket client | 8.23.1 | Cleared |
| zod 3.25.76, 4.4.3, 4.6.7 | [GHSA-mrhx-c7xc-m3w5](https://github.com/advisories/GHSA-mrhx-c7xc-m3w5) (high) | Forms, provider and lint schemas | 4.6.7 | Cleared |

Bun reported 17 candidate advisories and seven remaining. The Auth.js peer remains pinned to 0.37.4. An override generated peer warnings and left the pinned version present, so it was reverted. The app configures Convex email OTP and anonymous sign-in. Hosted reachability of Auth.js vulnerable branches is unverified and the open critical remains a release blocker. The five brace-expansion advisories concern lint glob handling. No speech workspace user input becomes a glob. A scoped remediation must retain the distinct major versions used by the lint dependency tree.

## Release validation remediation

The candidate pinned an old resolved Auth.js core despite Convex Auth 0.0.95 declaring the compatible range ^0.41.1. An explicit runtime peer pin at 0.41.3 resolves both GHSA-7rqj-j65f-68wh and GHSA-xmf8-cvqr-rfgj without changing Convex Auth's public API. The default offline bundle does not import hosted auth. The optional hosted bundle builds locally. Live auth configuration and reachability were outside this verification.

The five brace-expansion findings concerned transitive 1.x glob expansion in local or CI lint. Use compatible 1.1.22 for minimatch 3.x. Preserve the separate 5.1.2 resolver used by TypeScript ESLint. The explicit dev pin and deduplicated frozen lock avoid an older nested 1.x copy. A clean installation is the verification boundary. No advisory filters or exceptions were added.

Hosted deployment remains disabled independently of the scan. Re-enabling it requires a new reviewed workflow and independent production configuration verification.
