"""Generate GitHub Markdown and an HTML preview from the Mermaid source."""
from pathlib import Path
import html
root = Path(__file__).resolve().parents[1]
graph = (root / 'docs/roadmap.mmd').read_text()
(root / 'docs/graph.md').write_text('# Serpent roadmap graph\n\n```mermaid\n' + graph + '```\n')
(root / 'docs/preview.html').write_text('''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Serpent roadmap</title>
<style>body{margin:40px auto;padding:0 24px;max-width:1100px;font:16px system-ui;background:#101820;color:#e6f3ed}h1,a{color:#83e8b2}.mermaid{background:white;border-radius:12px;padding:24px;overflow:auto}</style>
<h1>Serpent development roadmap</h1><p>Gemma foundation → validation → dataset training → optimized release.</p>
<p>Requires internet to load Mermaid. <a href="roadmap.mmd">Graph source</a></p>
<pre class="mermaid">''' + html.escape(graph) + '''</pre>
<script type="module">
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11.12.2/dist/mermaid.esm.min.mjs';
mermaid.initialize({startOnLoad:true,securityLevel:'strict',theme:'default'});
</script></html>''')
print('Generated docs/graph.md and docs/preview.html')
