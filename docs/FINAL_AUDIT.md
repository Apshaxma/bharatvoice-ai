# Engineering audit

| Category | Maximum | Baseline | Upgrade | Evidence |
|---|---:|---:|---:|---|
| Core functionality | 15 | 8 | 11 | Real CPU ASR and editable transcripts. High speech error rates cap the score. |
| Architecture and code quality | 15 | 9 | 11 | Independent credential-free entry point, loopback worker and existing Convex dashboard. |
| Technical depth and originality | 15 | 5 | 11 | Bounded decoding, sample-rate conversion, measured speech experiment and transactional approval claims. |
| Testing and reliability | 15 | 7 | 11 | Unit, in-memory Convex, Python and controlled Chromium tests. No staging soak test. |
| Evaluation and reproducibility | 10 | 2 | 8 | Pinned artifacts and manifests for 80 human recordings. Convenience sample and no code-switching benchmark. |
| Security and privacy | 10 | 3 | 6 | Cloud upload disabled and ownership tightened. Dependency advisories and hosted verification remain open. |
| Documentation | 10 | 5 | 9 | Data and model cards, measured report, setup, privacy and interview guide. |
| Deployment and CI/CD | 5 | 2 | 4 | Separate verification and protected manual deployment. Hosted CI was not exercised. |
| User experience | 5 | 3 | 4 | Mobile layout, manual capture and cancellation, review and text fallback. |
| **Total** | **100** | **44** | **75** | Local portfolio prototype. |

The baseline passed 100 Bun tests and its production build. Baseline lint failed. The final verification covered the frozen install, TypeScript, ESLint, Bun coverage, both frontend build modes, Pytest and Ruff. Chromium exercised a labelled offline turn, a WAV file and controlled microphone capture with real local inference, cancellation, denied simulation, provider failure and a 390-pixel viewport. The Chromium fixture used browser-supplied media, with physical microphones outside the check.

The compatible dependency refresh reduced the high/critical advisory count from 38 to 17. Two critical advisories remain in reported dependency paths, including Auth.js and a Windows-specific cross-spawn advisory. These are scanner results and do not establish exploitability on the verified local path. Local Gitleaks source scan reported no findings. Public release remains on hold.
