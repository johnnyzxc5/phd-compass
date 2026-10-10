# Optional literature lookup and exact local reading

Use `python hub.py literature --help` in a clone or the installed scripts/literature.py. These tools use the active run, consume its acquisition budget and never create scientific claims automatically.

```bash
python hub.py literature search --run /private/run --question Q001 --provider openalex --entity authors --query 'Exact person name'
python hub.py literature search --run /private/run --question Q001 --provider arxiv --query 'Exact methodological query' --limit 5
python hub.py literature read --run /private/run --source S001 --find 'exact phrase' --max-chars 4000 --max-hits 3
```

Each HTTP request is one recorded search action; default compact output is five records, hard maximum ten. OpenAlex cursor and arXiv start pagination remain explicit. Names and author IDs are unresolved identity pointers. last_known_institutions is not current affiliation. Indexed abstracts, titles and citations do not establish methods or individual contribution. Promote a useful pointer only by capturing its actual primary source with research.py fetch.

Identical successful queries may be reused only within the same run, retaining original timestamps and action IDs. --refresh consumes another call. Failures remain failed, not empty-result proofs. No automatic quota purchase, account creation or provider fallback. arXiv requests are spaced within the run.

Optional OPENALEX_API_KEY is read from the user's environment and sent as a header without logging it. Provider access and quotas can change; no numerical free allowance is promised. If unavailable, use an explicitly recorded official search/browser call or retain uncertainty. See [OpenAlex authentication](https://docs.openalex.org/how-to-use-the-api/api-overview) and [arXiv's API manual](https://info.arxiv.org/help/api/user-manual.html).

Local read validates the run offline and returns exact stored slices with source ID, URL, hashes, original timestamps and zero-based locators. Paging cannot invent absent full text. Use excerpts in ordinary atomic claims; semantic review remains required. PDF/OCR conversion is not silently implemented by this release. No literature network calls during offline qualification or preference interpretation.
