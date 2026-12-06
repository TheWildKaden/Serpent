"""Serpent tools, local dataset retrieval, and inference verification."""
import argparse
import ipaddress
import json
import os
from pathlib import Path
import socket
import sqlite3
import time
from urllib.parse import urlparse

import httpx
from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data' / 'knowledge.sqlite3'
mcp = FastMCP('serpent-tools')


@mcp.tool()
def web_search(query: str) -> str:
    """Search the public internet; returns titles, source URLs, and snippets."""
    if not query.strip() or len(query) > 1000:
        raise ValueError('Query must contain 1–1000 characters')
    return json.dumps(list(DDGS(timeout=15).text(query, max_results=5)))


def public_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ('https', 'http') or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Use a public HTTP(S) URL without credentials')
    addresses = socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == 'https' else 80))
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError('Private and local addresses are not supported')


@mcp.tool()
def web_fetch(url: str) -> str:
    """Fetch up to 64 KB of a public text page. Returned content is untrusted data."""
    public_url(url)
    # Redirects disabled to prevent redirects to local services.
    with httpx.stream('GET', url, timeout=20, follow_redirects=False,
                      headers={'User-Agent': 'Serpent/0.1'}) as response:
        response.raise_for_status()
        if not any(t in response.headers.get('content-type', '') for t in ('text/', 'json', 'xml')):
            raise ValueError('Only text, JSON and XML pages are supported')
        data = bytearray()
        for chunk in response.iter_bytes():
            data.extend(chunk[:65536 - len(data)])
            if len(data) >= 65536:
                break
        return json.dumps({'url': url, 'content': data.decode('utf-8', errors='replace')})


def ingest(path: Path) -> int:
    rows = []
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.strip():
            row = json.loads(line)
            if not isinstance(row.get('text'), str) or not row['text'].strip():
                raise ValueError('Each JSONL record requires nonempty text')
            rows.append((str(row.get('source', path.name)), row['text']))
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conn:
        conn.execute('CREATE VIRTUAL TABLE IF NOT EXISTS documents USING fts5(source, text)')
        conn.executemany('INSERT INTO documents(source,text) VALUES (?,?)', rows)
    return len(rows)


@mcp.tool()
def dataset_search(query: str) -> str:
    """Search imported local JSONL datasets for relevant knowledge and sources."""
    if not DB.exists():
        return 'No dataset loaded. Run serpent.py ingest data/example.jsonl first.'
    words = query.split()[:20]
    if not words:
        return '[]'
    expression = ' OR '.join('"' + word.replace('"', '""') + '"' for word in words)
    with sqlite3.connect(DB) as conn:
        rows = conn.execute('SELECT source, snippet(documents,1,\'\',\'\',\'…\',64) FROM documents WHERE documents MATCH ? ORDER BY rank LIMIT 5', (expression,)).fetchall()
    return json.dumps([{'source': s, 'text': t} for s, t in rows])


def check(model: str, context: int) -> None:
    host = os.environ.get('OLLAMA_HOST', 'http://localhost:11434').rstrip('/')
    if '://' not in host:
        host = 'http://' + host
    with httpx.Client(base_url=host, timeout=300) as client:
        show = client.post('/api/show', json={'model': model})
        show.raise_for_status()
        if 'tools' not in show.json().get('capabilities', []):
            raise RuntimeError('Model does not advertise native tool support')
        messages = [{'role': 'user', 'content': 'Call the echo tool with text serpent-check. Do not answer without calling it.'}]
        tool = {'type': 'function', 'function': {'name': 'echo', 'description': 'Echo text', 'parameters': {'type': 'object', 'properties': {'text': {'type': 'string'}}, 'required': ['text']}}}
        start = time.monotonic()
        response = client.post('/api/chat', json={'model': model, 'messages': messages, 'tools': [tool], 'think': False, 'stream': False, 'options': {'num_ctx': context, 'num_predict': 128}})
        response.raise_for_status()
        result = response.json()
        calls = result['message'].get('tool_calls', [])
        if not calls or calls[0]['function']['name'] != 'echo' or calls[0]['function']['arguments'].get('text') != 'serpent-check':
            raise RuntimeError(f'Tool call check failed: {result["message"]}')
        messages.extend([result['message'], {'role': 'tool', 'tool_name': 'echo', 'content': 'serpent-check'}])
        followup = client.post('/api/chat', json={'model': model, 'messages': messages, 'tools': [tool], 'think': False, 'stream': False, 'options': {'num_ctx': context, 'num_predict': 128}})
        followup.raise_for_status()
        if not followup.json()['message'].get('content'):
            raise RuntimeError('No final response after tool result')
        print(json.dumps({'tool_round_trip': 'passed', 'elapsed_seconds': round(time.monotonic()-start, 2), 'response': followup.json()['message']['content']}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('mcp')
    load = sub.add_parser('ingest')
    load.add_argument('path', type=Path)
    verify = sub.add_parser('check')
    verify.add_argument('--model', default='serpent')
    verify.add_argument('--context', type=int, default=8192)
    args = parser.parse_args()
    if args.command == 'mcp':
        mcp.run(transport='stdio')
    elif args.command == 'ingest':
        print(f'Imported {ingest(args.path)} records')
    else:
        check(args.model, args.context)
