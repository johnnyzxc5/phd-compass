# Data and privacy

Default private workspace: `~/.phd-compass/`. Override it with PHD_COMPASS_HOME. Use a directory outside the source repository and outside any folder you publish.

```text
private workspace/
  profile/profile.json           current human profile
  profile/versions/NNNN/          prior profiles, objectives and policies
  portfolio.json                 discovery leads, curation and run index
  backups/                       portfolio versions before edits
  imports/RUN_UUID/              byte-preserved validated bundles
  private/acquisition.key        generated local HMAC signing key
  ... your isolated run folders and preference batches
```

The source repository contains executable tools, schemas, documentation and synthetic fixtures. It starts without a candidate profile or professor catalog. Nothing imports the original author's dataset. `.gitignore` helps keep common runtime directories and credentials out of Git; the default outside-repository location is the primary boundary. Git-ignore and pattern scanning cannot guarantee that arbitrarily named private text is safe to publish: review the actual release file list.

The local server binds to 127.0.0.1. Mutations require the exact local origin, and the server checks Host, limits JSON request sizes and serves a fixed asset list. It does not implement accounts, TLS or multi-user access. Do not expose it as a hosted public service.

The app has no telemetry or automatic synchronization. Research tools make external requests only during acquisition; providers receive the requested URLs/queries. Optional OPENALEX_API_KEY is read from the environment and sent as an authorization header, not a URL or log value. Never paste credentials into notes, calibration examples or source URLs.

Source bytes, quotes, hashes, acquisition receipts and semantic linkage are stored in private bundles. The signing key is generated per installation and is excluded from releases. HMAC receipts are local process checks, not public third-party certificates. A bundle signed on another installation cannot silently become locally attested evidence; do not export the key to make a foreign bundle pass. This release does not implement cross-installation signature migration.

JSON exports contain personal profile and portfolio summaries, **not** complete captured evidence. Back up the whole private workspace separately if you need recovery; keep the signing key private. The export file is private too. There is no automatic JSON restoration endpoint in this release; restored files and source bundles should be reviewed and validated before replacing a workspace.
