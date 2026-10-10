# Architecture and compatibility

PhD Compass has three layers:

1. **Calibration:** one standard-library implementation serves both the app and installed skills. It versions human answers and generates scientific-objective, geography-policy and preference resources.
2. **Research:** Python controller plus jsonschema. Sources are acquired, claims are reviewed by the host model, and independent decisions are projected deterministically. Optional literature, lead qualification and personal appeal operate alongside this pipeline.
3. **Explorer:** a standard-library loopback server and plain HTML/CSS/JavaScript. It reads local leads and immutable imported runs; curation changes neither claims nor research decisions.

```mermaid
flowchart LR
  Interview[Human interview] --> Profile[Confirmed local profile]
  Profile --> Run[Isolated research run]
  Sources[Captured primary sources] --> Claims[Atomic claims]
  Run --> Claims
  Claims --> Review[Model-authored scoped review]
  Review --> Decision[Independent decision axes]
  Decision --> Import[Validated immutable import]
  Import --> Explorer[Professor Explorer]
  Profile --> Appeal[Optional personal interpretation]
  Decision --> Appeal
```

The public contract is **phd-research/3.0.0**. Its schema replaces the private discipline-specific route vocabulary with generic contribution/learning routes. A named route still needs its own reviewed FIT inference. Generic routes are explanatory categories, not scores or compulsory gates. Preference sidecars use phd-preferences/2.0.0 to allow unverified human examples without fabricating source hashes. Qualification uses phd-compass-qualification/1.

The engine was derived from the private PhD Portfolio Hub supervisor controller. The public application is a clean, independent interface and store, not a dump of the private SQLite/Excel dataset. Old scoring views, hardcoded migration paths and private anchors are absent.

The retained historical schema supports regression coverage of earlier acquisition/semantic invariants. It is not a promise to import private 2.1.0 bundles, whose scientific route vocabulary and signing keys differ. Do not relabel old contracts or rewrite signed JSON to make an import pass. A future explicit migration must preserve origin bytes, provenance and semantic limitations.

Validation checks structure, source and objective integrity, exact excerpts, receipt linkage and supported decision premises. It cannot guarantee source reliability, full-text understanding, semantic entailment or academic outcomes. Profile snapshots and per-run decisions make those limits inspectable.
