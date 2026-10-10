"""Bounded literature discovery and verified local reading; never a claim writer.

Stdlib adapters using OpenAlex/arXiv public APIs. Search responses are leads,
not primary captures. Actual paper acquisition remains research.py fetch.
"""
from __future__ import annotations
import argparse
import json
import os
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
import research as r

VERSION = 'literature/1'
LIMIT = 5
MAX_RESULTS = 10
MAX_CHARS = 6000


def search_url(provider, entity, query, author_id=None, since=None, cursor='*', start=0, limit=LIMIT):
    r.require(1 <= limit <= MAX_RESULTS, 'Return 1–10 leads per call')
    r.require(query or author_id, 'An explicit bounded query or exact author ID is required')
    if since:
        datetime.strptime(since, '%Y-%m-%d')
    if provider == 'openalex':
        r.require(entity in ('works', 'authors'), 'OpenAlex entity must be works or authors')
        fields = 'id,display_name,orcid,last_known_institutions' if entity == 'authors' else 'id,doi,title,publication_date,authorships,primary_location'
        params = dict(select=fields, per_page=limit, cursor=cursor)
        if query: params['search'] = query
        filters = []
        if author_id:
            r.require(entity == 'works' and re.fullmatch(r'A\d+', author_id), 'Use an exact OpenAlex A… author ID; do not silently match names')
            filters.append('authorships.author.id:' + author_id)
        if since:
            r.require(entity == 'works', 'Date filter applies to works only')
            filters.append('from_publication_date:' + since)
        if filters: params['filter'] = ','.join(filters)
        if entity == 'works': params['sort'] = 'publication_date:desc'
        return 'https://api.openalex.org/' + entity + '?' + urlencode(params)
    r.require(provider == 'arxiv' and entity == 'works' and not author_id, 'arXiv supports work queries, not OpenAlex identities')
    r.require(start >= 0, 'Negative search offset')
    if since:
        query = '(' + query + ') AND submittedDate:[' + since.replace('-', '') + '0000 TO 999912312359]'
    return 'https://export.arxiv.org/api/query?' + urlencode(dict(search_query=query, start=start, max_results=limit, sortBy='submittedDate', sortOrder='descending'))


def compact(raw, provider, entity, start=0):
    """Deterministic projection; no summary, fit score or current-role assertion."""
    if provider == 'openalex':
        obj = json.loads(raw)
        r.require(isinstance(obj, dict) and isinstance(obj.get('results'), list) and isinstance(obj.get('meta'), dict), 'Malformed OpenAlex response, including error bodies returned as HTTP 200')
        rows = []; seen = set()
        for w in obj['results']:
            identifier = w.get('id', '')
            prefix = 'A' if entity == 'authors' else 'W'
            r.require(re.fullmatch('https://openalex.org/' + prefix + r'\d+', identifier), 'OpenAlex result has invalid identity')
            if identifier in seen: continue
            seen.add(identifier)
            if entity == 'authors':
                rows.append(dict(id=identifier, name=w.get('display_name'), orcid=w.get('orcid'),
                                 historical_institution_pointers=w.get('last_known_institutions') or [], identity='UNRESOLVED'))
            else:
                authors = [dict(id=a.get('author', {}).get('id'), name=a.get('author', {}).get('display_name')) for a in w.get('authorships', [])]
                loc = w.get('primary_location') or {}
                rows.append(dict(id=identifier, doi=w.get('doi'), title=w.get('title'), date=w.get('publication_date'),
                                 authors=authors[:6], authors_total=len(authors), authors_omitted=max(0, len(authors)-6),
                                 primary_url=loc.get('landing_page_url'), pdf_url=loc.get('pdf_url')))
        meta = obj['meta']
        r.require(isinstance(meta.get('count'), int) and meta['count'] >= 0 and 'next_cursor' in meta, 'Search response lacks coverage/cursor metadata')
        return dict(results=rows, returned=len(rows), total_results=meta['count'], next_cursor=meta['next_cursor'],
                    has_more=meta['next_cursor'] is not None, coverage='NOT_COMPLETE' if meta['next_cursor'] is not None else 'EXHAUSTED_QUERY_RESULTS',
                    reported_api_cost=meta.get('cost_usd'))
    ns = {'a': 'http://www.w3.org/2005/Atom', 'o': 'http://a9.com/-/spec/opensearch/1.1/'}
    feed = ET.fromstring(raw)
    r.require(feed.tag == '{http://www.w3.org/2005/Atom}feed', 'Malformed arXiv response')
    total = feed.findtext('o:totalResults', namespaces=ns)
    r.require(total is not None and total.isdigit(), 'arXiv response lacks coverage metadata')
    rows = []; seen = set()
    for entry in feed.findall('a:entry', ns):
        url = entry.findtext('a:id', default='', namespaces=ns)
        identifier = r.arxiv_id(url)
        r.require(identifier and re.search(r'v\d+$', identifier), 'Search entry lacks an exact arXiv paper version')
        if identifier in seen: continue
        seen.add(identifier)
        authors = [e.findtext('a:name', namespaces=ns) for e in entry.findall('a:author', ns)]
        rows.append(dict(id=identifier, title=r.norm(entry.findtext('a:title', default='', namespaces=ns)),
                         authors=authors[:6], authors_total=len(authors), authors_omitted=max(0, len(authors)-6),
                         published=entry.findtext('a:published', namespaces=ns), updated=entry.findtext('a:updated', namespaces=ns),
                         primary_url='https://arxiv.org/abs/' + identifier))
    next_start = start + len(rows)
    r.require(rows or int(total) == 0 or start >= int(total), 'arXiv unexpectedly returned an empty page')
    return dict(results=rows, returned=len(rows), total_results=int(total), has_more=next_start < int(total),
                next_start=next_start if next_start < int(total) else None, coverage='NOT_COMPLETE' if next_start < int(total) else 'EXHAUSTED_QUERY_RESULTS')


def search(run, folder, question, provider, entity='works', query='', author_id=None, since=None, cursor='*', start=0, limit=LIMIT, refresh=False):
    r.validate(run, folder)
    r.require(run['contract'] == r.SUPERVISOR_CONTRACT and run['state'] == 'ACTIVE', 'Search requires an active supervisor-contract run')
    q = r.item(run, 'questions', question)
    r.require(q['state'] == 'OPEN' and q['public_research'], 'Search needs an open public question')
    url = search_url(provider, entity, query, author_id, since, cursor, start, limit)
    # Cache only within this run. Retrieval time remains the original time.
    old = next((a for a in reversed(run['actions']) if a['kind'] == 'SEARCH' and a['target'] == url and a['tool'] == VERSION and a['outcome'] == 'OK'), None)
    if old and not refresh:
        raw = r.safe_path(folder, old['capture_path']).read_bytes()
        output = compact(raw, provider, entity, start)
        return dict(protocol=VERSION, evidence_role='DISCOVERY_ONLY', provider=provider, query_url=url, cached=True,
                    action_id=old['id'], action_question_id=old['question_id'], requested_question_id=question,
                    retrieved_at=old['ended_at'], raw_sha256=old['capture_sha256'], **output)
    a = r.reserve(run, question, 'SEARCH', url, VERSION)
    r.save(run, folder)
    try:
        if provider == 'arxiv':
            prior = [x for x in run['actions'][:-1] if x['tool'] == VERSION and 'export.arxiv.org' in x['target'] and x['ended_at']]
            if prior:
                elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(prior[-1]['ended_at'])).total_seconds()
                if elapsed < 3: time.sleep(3 - elapsed)
        headers = {'User-Agent': 'phd-supervisor-research/literature-1', 'Accept': 'application/json' if provider == 'openalex' else 'application/atom+xml'}
        # Header avoids persisting a secret in URLs, logs, cache keys or reports.
        if provider == 'openalex' and os.environ.get('OPENALEX_API_KEY'):
            key = os.environ['OPENALEX_API_KEY']
            r.require(len(key) <= 2048 and not any(c.isspace() for c in key), 'Malformed configured OpenAlex key; value omitted')
            headers['Authorization'] = 'Bearer ' + key
        with urlopen(Request(url, headers=headers), timeout=25) as response:
            r.require(response.getcode() == 200, 'Search HTTP status is not 200')
            r.require(urlsplit(response.geturl()).hostname == urlsplit(url).hostname, 'Search redirected to another host')
            raw = response.read(r.MAX_BYTES + 1)
            r.require(len(raw) <= r.MAX_BYTES, 'Search response exceeds 8 MiB')
        log = 'tool_logs/' + a['id'] + '.search'
        r.safe_path(folder, log).parent.mkdir(exist_ok=True)
        r.safe_path(folder, log).write_bytes(raw)
        a.update(capture_path=log, capture_sha256=r.digest(raw))
        output = compact(raw, provider, entity, start)
        r.require(output['returned'] <= limit, 'Provider returned more records than requested')
        r.finish(a, 'OK', 'Discovery-only metadata; no primary source or claim created')
        r.event(run, 'literature_search', a['id'] + ' ' + provider)
        r.save(run, folder)
        return dict(protocol=VERSION, evidence_role='DISCOVERY_ONLY', provider=provider, query_url=url, cached=False,
                    action_id=a['id'], action_question_id=question, requested_question_id=question, retrieved_at=a['ended_at'], raw_sha256=a['capture_sha256'], **output)
    except Exception as exc:
        if a['outcome'] == 'PENDING': r.finish(a, 'FAILED', type(exc).__name__ + ': ' + str(exc))
        r.event(run, 'literature_search_failed', a['id'])
        r.save(run, folder)
        raise


def read_source(run, folder, source_id, start=0, max_chars=MAX_CHARS, find=None, max_hits=3):
    r.validate(run, folder)  # Offline receipt/raw/text/metadata/quote integrity checks.
    r.require(0 <= start and 200 <= max_chars <= 12000 and 1 <= max_hits <= 5, 'Invalid bounded read range')
    s = r.item(run, 'sources', source_id)
    text = r.safe_path(folder, s['text_path']).read_text(encoding='utf-8')
    r.require(start <= len(text), 'Read offset exceeds captured text length')
    base = dict(protocol=VERSION, source_id=s['id'], url=s['url'], title=s['title'], metadata=s['metadata'],
                source_capture=s['capture'], raw_sha256=s['raw_sha256'], text_sha256=s['text_sha256'], captured_at=s['captured_at'],
                content_date=s['content_date'], text_length=len(text), locator_basis='zero-based character offsets in captured normalized text')
    if not find:
        end = min(len(text), start + max_chars)
        return dict(**base, start=start, end=end, text=text[start:end], truncated=start > 0 or end < len(text),
                    next_start=end if end < len(text) else None)
    r.require(find.strip() and len(find) <= 200, 'Use a nonempty literal search term of at most 200 characters')
    selected = []; total_matches = 0; next_match = None
    for match in re.finditer(re.escape(find), text, re.IGNORECASE):
        total_matches += 1
        if match.start() < start: continue
        if len(selected) < max_hits: selected.append(match)
        elif next_match is None: next_match = match.start()
    width = max_chars // max_hits
    passages = []
    for m in selected:
        lo = max(0, m.start() - min(300, width // 4)); hi = min(len(text), lo + width)
        passages.append(dict(start=lo, end=hi, match_start=m.start(), text=text[lo:hi]))
    return dict(**base, query=find, total_matches=total_matches, passages=passages,
                next_start=next_match,
                truncated=bool(passages) and (next_match is not None or any(p['start'] > 0 or p['end'] < len(text) for p in passages)),
                note='Literal retrieval, not semantic absence or full-paper review; missing terms prove no scientific negative')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    searchp = sub.add_parser('search')
    searchp.add_argument('--run', required=True); searchp.add_argument('--question', required=True)
    searchp.add_argument('--provider', choices=['openalex', 'arxiv'], required=True)
    searchp.add_argument('--entity', choices=['works', 'authors'], default='works')
    searchp.add_argument('--query', default=''); searchp.add_argument('--author-id')
    searchp.add_argument('--since'); searchp.add_argument('--cursor', default='*'); searchp.add_argument('--start', type=int, default=0)
    searchp.add_argument('--limit', type=int, default=LIMIT); searchp.add_argument('--refresh', action='store_true')
    readp = sub.add_parser('read')
    readp.add_argument('--run', required=True); readp.add_argument('--source', required=True)
    readp.add_argument('--start', type=int, default=0); readp.add_argument('--max-chars', type=int, default=MAX_CHARS)
    readp.add_argument('--find'); readp.add_argument('--max-hits', type=int, default=3)
    args = p.parse_args(); folder = Path(args.run).resolve()
    if args.cmd == 'read':
        output = read_source(r.read_json(folder/'run.json'), folder, args.source, args.start, args.max_chars, args.find, args.max_hits)
    else:
        with r.locked(folder):
            output = search(r.read_json(folder/'run.json'), folder, args.question, args.provider, args.entity, args.query,
                            args.author_id, args.since, args.cursor, args.start, args.limit, args.refresh)
    print(json.dumps(output, ensure_ascii=False, separators=(',', ':')))


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, ET.ParseError) as exc:
        print('ERROR: ' + str(exc), file=r.sys.stderr)
        raise SystemExit(2)
