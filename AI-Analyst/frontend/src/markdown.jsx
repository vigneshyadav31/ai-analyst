// markdown.jsx — a tiny, dependency-free Markdown → React renderer.
// Safe by construction: text is only ever placed in React text nodes (auto-escaped) and
// the only attribute we set is a sanitized href. No dangerouslySetInnerHTML, no HTML pass-through.

const SAFE_HREF = /^(https?:|mailto:)/i;

// ---- inline: `code`, **bold**, *italic* / _italic_, [text](url), bare URLs ----
function inline(text, keyBase) {
  const nodes = [];
  let key = 0;
  const push = (n) => nodes.push(typeof n === "string" ? n : { ...n, key: `${keyBase}-${key++}` });

  // Split out inline code first so its contents are never re-parsed.
  const parts = text.split(/(`[^`]+`)/g);
  for (const part of parts) {
    if (!part) continue;
    if (part.startsWith("`") && part.endsWith("`") && part.length > 1) {
      nodes.push(<code key={`${keyBase}-${key++}`} className="md-code">{part.slice(1, -1)}</code>);
      continue;
    }
    emphasize(part, nodes, keyBase, () => key++);
  }
  return nodes;
}

function emphasize(text, nodes, keyBase, nextKey) {
  // Tokenize links, bold, italic in one left-to-right pass.
  const re = /\[([^\]]+)\]\((https?:\/\/[^\s)]+|mailto:[^\s)]+)\)|(\*\*|__)(.+?)\3|(\*|_)(.+?)\5|(https?:\/\/[^\s]+)/g;
  let last = 0;
  let m;
  while ((m = re.exec(text))) {
    if (m.index > last) nodes.push(text.slice(last, m.index));
    if (m[1] !== undefined) {
      const href = SAFE_HREF.test(m[2]) ? m[2] : undefined;
      nodes.push(
        <a key={`${keyBase}-${nextKey()}`} href={href} target="_blank" rel="noopener noreferrer" className="md-link">
          {m[1]}
        </a>
      );
    } else if (m[3]) {
      nodes.push(<strong key={`${keyBase}-${nextKey()}`}>{m[4]}</strong>);
    } else if (m[5]) {
      nodes.push(<em key={`${keyBase}-${nextKey()}`}>{m[6]}</em>);
    } else if (m[7]) {
      const href = SAFE_HREF.test(m[7]) ? m[7] : undefined;
      nodes.push(
        <a key={`${keyBase}-${nextKey()}`} href={href} target="_blank" rel="noopener noreferrer" className="md-link">
          {m[7]}
        </a>
      );
    }
    last = re.lastIndex;
  }
  if (last < text.length) nodes.push(text.slice(last));
}

// Join inline pieces of one line, keeping single newlines as <br/>.
function lineWithBreaks(text, keyBase) {
  const lines = text.split("\n");
  const out = [];
  lines.forEach((ln, i) => {
    out.push(...inline(ln, `${keyBase}-l${i}`));
    if (i < lines.length - 1) out.push(<br key={`${keyBase}-br${i}`} />);
  });
  return out;
}

export function Markdown({ text = "" }) {
  const src = String(text).replace(/\r\n/g, "\n");
  const blocks = [];
  const lines = src.split("\n");
  let i = 0;
  let k = 0;

  while (i < lines.length) {
    const line = lines[i];

    // fenced code block
    if (/^```/.test(line.trim())) {
      const buf = [];
      i++;
      while (i < lines.length && !/^```/.test(lines[i].trim())) buf.push(lines[i++]);
      i++; // closing fence
      blocks.push(
        <pre key={k++} className="md-pre">
          <code>{buf.join("\n")}</code>
        </pre>
      );
      continue;
    }

    // blank line
    if (line.trim() === "") {
      i++;
      continue;
    }

    // heading
    const h = line.match(/^(#{1,4})\s+(.*)$/);
    if (h) {
      const level = h[1].length;
      const Tag = `h${Math.min(level + 2, 6)}`; // h1..h4 -> h3..h6, keep UI hierarchy sane
      blocks.push(
        <Tag key={k++} className="md-h">
          {inline(h[2], `h${k}`)}
        </Tag>
      );
      i++;
      continue;
    }

    // blockquote
    if (/^>\s?/.test(line)) {
      const buf = [];
      while (i < lines.length && /^>\s?/.test(lines[i])) buf.push(lines[i++].replace(/^>\s?/, ""));
      blocks.push(
        <blockquote key={k++} className="md-quote">
          {lineWithBreaks(buf.join("\n"), `q${k}`)}
        </blockquote>
      );
      continue;
    }

    // unordered list
    if (/^\s*[-*•]\s+/.test(line)) {
      const items = [];
      while (i < lines.length && /^\s*[-*•]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*[-*•]\s+/, ""));
        i++;
      }
      blocks.push(
        <ul key={k++} className="md-ul">
          {items.map((it, j) => (
            <li key={j}>{inline(it, `ul${k}-${j}`)}</li>
          ))}
        </ul>
      );
      continue;
    }

    // ordered list
    if (/^\s*\d+[.)]\s+/.test(line)) {
      const items = [];
      while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*\d+[.)]\s+/, ""));
        i++;
      }
      blocks.push(
        <ol key={k++} className="md-ol">
          {items.map((it, j) => (
            <li key={j}>{inline(it, `ol${k}-${j}`)}</li>
          ))}
        </ol>
      );
      continue;
    }

    // paragraph: gather until blank line or block start
    const buf = [line];
    i++;
    while (
      i < lines.length &&
      lines[i].trim() !== "" &&
      !/^```/.test(lines[i].trim()) &&
      !/^(#{1,4})\s/.test(lines[i]) &&
      !/^>\s?/.test(lines[i]) &&
      !/^\s*[-*•]\s+/.test(lines[i]) &&
      !/^\s*\d+[.)]\s+/.test(lines[i])
    ) {
      buf.push(lines[i++]);
    }
    blocks.push(
      <p key={k++} className="md-p">
        {lineWithBreaks(buf.join("\n"), `p${k}`)}
      </p>
    );
  }

  return <div className="md">{blocks}</div>;
}
