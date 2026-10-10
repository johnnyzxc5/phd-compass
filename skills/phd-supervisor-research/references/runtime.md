# Host model review protocol

The controller never calls a language model. The selected host model reasons directly about bounded review/decision packets. Supported adapters link its response to the real system transcript and sign a local receipt. This attests process linkage, not semantic truth or independence from the current conversation.

## Codex

1. Run `research.py packet --stage review --claim C001` or `--stage decide` and inspect the returned object including packet_hash.
2. Author the new JSON response with a literal **Add File** apply_patch against an absolute path. Emit it after the packet output. The adapter accepts direct apply_patch, or a functions.exec whose entire content is one literal `await tools.apply_patch("...")` / `text(await tools.apply_patch("..."));` call. It rejects variables, concatenation, template interpolation, loops and helper-generated responses.
3. Commit with --file and the actual current Codex rollout under `$CODEX_HOME/sessions/` or `~/.codex/sessions/`, named rollout-*.jsonl and carrying real session metadata. The controller discovers ordered packet/model steps automatically; explicit step indices remain available when needed.

Do not generate a transcript, pass a response made with shell/Python serialization as direct model output, or copy a prior packet hash. If this host's rollout format differs or is unavailable, preserve the unverified work and report the adapter limitation.

## Antigravity

Use the host's model write_to_file tool directly after the packet. Commit against its actual `.system_generated/logs/transcript_full.jsonl` under `~/.gemini/antigravity/brain/`. Packet/model step ordering and content are verified. No substitute transcript is supported.

## Other hosts

Setup, lead maintenance and acquisition are portable Python workflows. Full attestation is not automatically portable: add a tested adapter for a host's genuine system records before claiming reviewed status. Do not weaken source or review requirements. Unverified notes can remain useful discovery material.

## Private local resources

PHD_COMPASS_HOME defaults to `~/.phd-compass`. The controller generates `private/acquisition.key` there as needed. PHD_RESEARCH_KEY_FILE may point to another absolute private file. No signing key is bundled. This key is not a model API credential. Keep the genuine transcript and original bytes private; published code and synthetic tests do not contain candidate conversations.
