# Release decision

Approve a local, supervised portfolio demonstration with transcript review. Hold public deployment. Before release, verify inherited asset rights, provision protected environment reviewers and scoped credentials, test cloud auth and quotas on an approved staging environment, establish retention for legacy storage, and run hosted CI. Speech acceptance requires separately specified accuracy criteria, independent speakers and real microphone testing. See EVALUATION_REPORT.md for measured baseline quality.

The local adapter needs no Convex deployment. The installed Convex CLI and source support anonymous/local deployments, but the complete application including auth and model services was not proven credential-free using Convex alone. The demonstrated credential-free path is the local adapter.

The final Bun registry scan still reports 2 critical and 15 high dependency advisories after compatible updates. Resolve or document applicability of each relevant advisory before public release.

The independent audit supersedes earlier dependency counts. See [dependency findings](DEPENDENCY_SECURITY.md). Hosted publication remains blocked. The local browser discards pending recognition when leaving the Assistant. A running worker can still finish under its deadline.

Recommendation after independent audit is a supervised local engineering demonstration with editable transcripts and explicit route confirmation. Holdout errors remain severe. Use the README's portfolio framing and the measured results, with no streaming or reliable multilingual accuracy claim.
