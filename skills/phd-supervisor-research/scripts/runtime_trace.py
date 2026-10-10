"""Codex system-rollout adapter for model-authored semantic responses.

No transcript generation, JavaScript execution or helper-generated JSON accepted.
This attests a model response after packet exposure, not semantic correctness.
"""
from __future__ import annotations
import json
import re
from pathlib import Path


def require(ok, reason):
    if not ok: raise ValueError(reason)


def patch_input(payload):
    name = payload.get('name', '').split('.')[-1]
    if payload.get('type') != 'custom_tool_call': return None
    if name == 'apply_patch': return payload.get('input')
    if name != 'exec': return None
    code = payload.get('input', '').strip()
    # Only a single, literal, model-authored patch. Reject shell/Python builders,
    # variables, concatenation, interpolation, extra statements and batch loops.
    wrapped = code.startswith('text(')
    prefix = 'text(await tools.apply_patch(' if wrapped else 'await tools.apply_patch('
    if not code.startswith(prefix): return None
    try: value, end = json.JSONDecoder().raw_decode(code[len(prefix):])
    except (ValueError, TypeError): return None
    suffix = code[len(prefix)+end:].strip()
    if suffix not in (('));', '))') if wrapped else (');', ')')): return None
    return value if isinstance(value, str) else None


def emitted_json(payload, response_file):
    patch = patch_input(payload)
    if not patch: return None
    lines = patch.splitlines()
    if len(lines) < 4 or lines[0] != '*** Begin Patch' or lines[-1] != '*** End Patch': return None
    if not lines[1].startswith('*** Add File: '): return None
    target = Path(lines[1][len('*** Add File: '):])
    if not target.is_absolute() or target.resolve() != Path(response_file).resolve(): return None
    if not all(line.startswith('+') for line in lines[2:-1]): return None
    try: return json.loads('\n'.join(line[1:] for line in lines[2:-1]))
    except (ValueError, TypeError): return None


def packet_in_output(value, packet_hash):
    """Find an actual packet object in a tool result, including nested exec output."""
    if isinstance(value, dict):
        if value.get('packet_hash') == packet_hash and value.get('stage') in ('review', 'decide') and value.get('run_id') and value.get('contract', '').startswith('phd-research/'):
            return True
        return any(packet_in_output(v, packet_hash) for k, v in value.items() if k in ('text', 'output', 'content', 'value'))
    if isinstance(value, list): return any(packet_in_output(v, packet_hash) for v in value)
    if not isinstance(value, str) or packet_hash not in value: return False
    decoder = json.JSONDecoder()
    for match in re.finditer(r'[\[{]', value):
        try: obj, _ = decoder.raw_decode(value[match.start():])
        except ValueError: continue
        if packet_in_output(obj, packet_hash): return True
    return False


def records(path, root):
    path = Path(path).resolve()
    require(path.is_relative_to(Path(root).resolve()) and re.fullmatch(r'rollout-.+\.jsonl', path.name), 'Review needs a Codex system rollout under its sessions directory')
    require(path.is_file(), 'Codex rollout is unavailable; do not create a substitute')
    with path.open(encoding='utf-8') as stream:
        first = stream.readline(); header = json.loads(first)
        require(header.get('type') == 'session_meta' and header.get('payload', {}).get('id'), 'Missing Codex session metadata')
        yield 0, header
        for i, line in enumerate(stream, 1):
            try: record = json.loads(line)
            except ValueError:
                # The current rollout may have one partially appended final line.
                require(not stream.read().strip(), 'Malformed interior Codex rollout record')
                break
            yield i, record


def discover(response_file, transcript_file, packet_hash, root):
    expected = json.loads(Path(response_file).read_text(encoding='utf-8'))
    require(expected.get('packet_hash') == packet_hash, 'Response/packet mismatch')
    packet_step = None; matches = []
    for i, record in records(transcript_file, root):
        if record.get('type') != 'response_item': continue
        p = record.get('payload', {})
        if p.get('type') in ('custom_tool_call_output', 'function_call_output') and packet_in_output(p.get('output'), packet_hash):
            packet_step = i
        if packet_step is not None and i > packet_step and emitted_json(p, response_file) == expected:
            matches.append((packet_step, i))
    require(len(matches) == 1, 'Expected exactly one literal model file-write after the packet tool result in the Codex rollout')
    return matches[0]


def verify(response_file, transcript_file, packet_step, model_step, packet_hash, root):
    require(isinstance(packet_step, int) and isinstance(model_step, int) and 0 <= packet_step < model_step, 'Model review must follow its packet')
    found = {i: record for i, record in records(transcript_file, root) if i in (packet_step, model_step)}
    require(len(found) == 2 and all(x.get('type') == 'response_item' for x in found.values()), 'Codex packet/model records missing')
    packet = found[packet_step]['payload']; model = found[model_step]['payload']
    require(packet.get('type') in ('custom_tool_call_output', 'function_call_output') and packet_in_output(packet.get('output'), packet_hash), 'Codex tool result does not contain the exact packet')
    expected = json.loads(Path(response_file).read_text(encoding='utf-8'))
    require(expected.get('packet_hash') == packet_hash and emitted_json(model, response_file) == expected, 'Response was not a matching literal model file-write; helper-produced reviews are forbidden')
    return dict(runtime='CODEX', mechanism='codex-literal-patch/1', transcript=str(Path(transcript_file).resolve()),
                packet_step=packet_step, model_step=model_step)
