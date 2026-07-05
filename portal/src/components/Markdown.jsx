import { useEffect, useMemo, useRef, useState } from 'react';
import { marked } from 'marked';
import hljs from 'highlight.js/lib/common';
import DOMPurify from 'dompurify';
import { Check, Copy } from 'lucide-react';
import { createRoot } from 'react-dom/client';

marked.setOptions({
  gfm: true,
  breaks: false,
  highlight(code, lang) {
    try {
      if (lang && hljs.getLanguage(lang)) {
        return hljs.highlight(code, { language: lang }).value;
      }
      return hljs.highlightAuto(code).value;
    } catch {
      return code;
    }
  },
});

function CopyButton({ getText }) {
  const [done, setDone] = useState(false);
  return (
    <button
      className="code-copy btn btn-ghost !px-2 !py-1 border"
      style={{ background: 'var(--bg-card)' }}
      title="Copy code"
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(getText());
          setDone(true);
          setTimeout(() => setDone(false), 1400);
        } catch {
          /* clipboard blocked */
        }
      }}
    >
      <span className="inline-flex items-center gap-1 text-xs">
        {done ? <Check size={13} /> : <Copy size={13} />}
        {done ? 'Copied' : 'Copy'}
      </span>
    </button>
  );
}

export default function Markdown({ source }) {
  const containerRef = useRef(null);
  const rootsRef = useRef([]);

  const html = useMemo(() => {
    const raw = marked.parse(source || '');
    return DOMPurify.sanitize(raw, { ADD_ATTR: ['target', 'rel'] });
  }, [source]);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;
    // Open external links in a new tab.
    container.querySelectorAll('a[href^="http"]').forEach((a) => {
      a.setAttribute('target', '_blank');
      a.setAttribute('rel', 'noreferrer noopener');
    });
    // Wrap code blocks and mount copy buttons.
    rootsRef.current.forEach((r) => r.unmount());
    rootsRef.current = [];
    container.querySelectorAll('pre').forEach((pre) => {
      if (pre.parentElement?.classList.contains('code-wrap')) return;
      const wrap = document.createElement('div');
      wrap.className = 'code-wrap';
      pre.parentNode.insertBefore(wrap, pre);
      wrap.appendChild(pre);
      const holder = document.createElement('div');
      wrap.appendChild(holder);
      const root = createRoot(holder);
      root.render(<CopyButton getText={() => pre.innerText} />);
      rootsRef.current.push(root);
    });
    return () => {
      // Defer unmount to avoid React race during synchronous re-render.
      const roots = rootsRef.current;
      rootsRef.current = [];
      queueMicrotask(() => roots.forEach((r) => r.unmount()));
    };
  }, [html]);

  return (
    <div
      ref={containerRef}
      className="prose-portal"
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}
