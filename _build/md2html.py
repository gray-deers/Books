# -*- coding: utf-8 -*-
"""Small dependency-free Markdown → HTML converter for the book translation.

Handles the subset of Markdown used in _src_dev/translation/*.md:
ATX headings (with stable ids), paragraphs, blockquotes/callouts, fenced code
blocks, pipe tables, ordered/unordered (nested) lists, inline code, bold,
italic, links and figure/table caption paragraphs.

All source HTML is escaped; only converter-generated markup is emitted.
"""
import html
import re

SLUG_RE = re.compile(r"[^\w\u0600-\u06FF]+", re.UNICODE)
CALLOUT_PREFIXES = (
    ("نکته", "note"),
    ("هشدار", "warn"),
    ("مهم", "important"),
    ("نکتهٔ عملی", "tip"),
    ("ترفند", "tip"),
    ("توجه", "warn"),
)
CAPTION_RE = re.compile(r"^\*\*(?:شکل|جدول|لیستینگ|نمودار|کادر|کد)\b")


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def _is_fence(line):
    m = re.match(r"^\s*```+\s*([\w+#.-]*)\s*$", line)
    return m


def _is_hr(line):
    s = line.strip()
    return len(s) >= 3 and s.count(s[0]) == len(s) and s[0] in "-*_"


def _is_table_sep(line):
    s = line.strip()
    if "|" not in s:
        return False
    cells = _split_row(s)
    if not cells:
        return False
    for c in cells:
        if not re.match(r"^:?-{2,}:?$", c.strip()):
            return False
    return True


def _split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    # split on unescaped pipes
    out, cur, i = [], [], 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("|")
            i += 2
            continue
        if ch == "|":
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    out.append("".join(cur).strip())
    return out


def _protect_code_spans(text, store):
    """Replace inline code spans with placeholders; return text."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "`":
            j = i
            while j < n and text[j] == "`":
                j += 1
            ticks = j - i
            close = text.find("`" * ticks, j)
            if close != -1:
                code = text[j:close]
                if len(code) >= 2 and code.startswith(" ") and code.endswith(" ") and code.strip():
                    code = code[1:-1]
                key = f"\x00C{len(store)}\x00"
                store.append(f'<code class="md-inline-code">{esc(code)}</code>')
                out.append(key)
                i = close + ticks
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _restore(text, store):
    for idx, val in enumerate(store):
        text = text.replace(f"\x00C{idx}\x00", val)
    return text


def inline(text):
    """Convert inline Markdown on a single logical line/chunk to HTML."""
    store = []
    t = _protect_code_spans(text, store)
    t = esc(t)

    # links: [label](url)
    def link_repl(m):
        label, url = m.group(1), m.group(2).strip()
        url = html.unescape(url)
        if not re.match(r"^(https?:|mailto:|#|\.{0,2}/|[\w./-]+\.html(?:#[\w-]+)?$)", url):
            return m.group(0)
        ext = bool(re.match(r"^https?:", url))
        attrs = ' target="_blank" rel="noopener noreferrer"' if ext else ""
        return f'<a href="{attr(url)}"{attrs}>{label}</a>'

    t = re.sub(r"\[([^\]\n]+)\]\(([^)\s]+)\)", link_repl, t)

    # superscript / subscript notation used in the Book 1 translation
    t = re.sub(r"\^\{([^{}<>\n]+)\}", r"<sup>\1</sup>", t)
    t = re.sub(r"_\{([^{}<>\n]+)\}", r"<sub>\1</sub>", t)

    # bold-italic, bold, italic
    t = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", t, flags=re.S)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t, flags=re.S)
    # italic with single asterisk; avoid spaces just inside markers
    t = re.sub(r"(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = _restore(t, store)
    return t


def _plain(text):
    """Strip inline Markdown for TOC/aria labels."""
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[*_`]+", "", t)
    return t.strip()


class _Renderer:
    def __init__(self):
        self.h2 = 0
        self.h3 = 0
        self.h4 = 0
        self.headings = []  # (level, id, raw_text)
        self.title = ""

    # ---------- inline block helpers ----------
    def para(self, lines, cls=None):
        text = " ".join(s.strip() for s in lines if s.strip())
        if not text:
            return ""
        if cls is None and CAPTION_RE.match(text):
            cls = "fig-caption"
        c = f' class="{cls}"' if cls else ""
        return f"<p{c}>{inline(text)}</p>\n"

    def heading(self, line):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if not m:
            return ""
        level = len(m.group(1))
        raw = m.group(2).strip()
        if level == 1:
            if not self.title:
                self.title = raw
            return ""
        if level == 2:
            self.h2 += 1
            self.h3 = 0
            self.h4 = 0
            hid = f"sec-{self.h2}"
            self.headings.append((2, hid, raw))
            return f'<h2 id="{hid}">{inline(raw)}</h2>\n'
        if level == 3:
            self.h3 += 1
            self.h4 = 0
            hid = f"sec-{self.h2}-{self.h3}"
            self.headings.append((3, hid, raw))
            return f'<h3 id="{hid}">{inline(raw)}</h3>\n'
        if level == 4:
            self.h4 += 1
            hid = f"sec-{self.h2}-{self.h3}-{self.h4}"
            self.headings.append((4, hid, raw))
            return f'<h4 id="{hid}">{inline(raw)}</h4>\n'
        return f"<h{level}>{inline(raw)}</h{level}>\n"

    def code_block(self, lang, lines):
        code = "\n".join(lines)
        lang = (lang or "text").strip()
        lang_cls = re.sub(r"[^\w+#.-]", "", lang) or "text"
        label = esc(lang)
        return (
            f'<div class="code-block" dir="ltr">'
            f'<div class="code-bar"><span class="code-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
            f'<span class="code-lang">{label}</span></div>'
            f'<pre><code class="language-{attr(lang_cls)}">{esc(code)}</code></pre></div>\n'
        )

    def table(self, rows_raw):
        header = _split_row(rows_raw[0])
        aligns = []
        for c in _split_row(rows_raw[1]):
            c = c.strip()
            if c.startswith(":") and c.endswith(":"):
                aligns.append("center")
            elif c.endswith(":"):
                aligns.append("left")
            else:
                aligns.append("")
        ncol = len(header)
        aligns = (aligns + [""] * ncol)[:ncol]

        def cell(tag, val, al):
            style = f' style="text-align:{al}"' if al else ""
            return f"<{tag}{style}>{inline(val)}</{tag}>"

        ths = "".join(cell("th", c, a) for c, a in zip(header, aligns))
        body = []
        for r in rows_raw[2:]:
            cells = _split_row(r)
            cells = (cells + [""] * ncol)[:ncol]
            body.append("<tr>" + "".join(cell("td", c, a) for c, a in zip(cells, aligns)) + "</tr>")
        return (
            '<div class="md-table-wrap" tabindex="0" role="region" aria-label="جدول">'
            f"<table class=\"md-table\"><thead><tr>{ths}</tr></thead>"
            f"<tbody>{''.join(body)}</tbody></table></div>\n"
        )

    def blockquote(self, lines):
        # strip markers and split into logical paragraphs
        inner = []
        for ln in lines:
            s = ln
            if s.lstrip().startswith(">"):
                s = s.lstrip()[1:]
                if s.startswith(" "):
                    s = s[1:]
            inner.append(s)
        # join consecutive non-empty lines within paragraphs, keep blank breaks
        groups, cur = [], []
        for s in inner:
            if s.strip():
                cur.append(s.strip())
            else:
                if cur:
                    groups.append(" ".join(cur))
                    cur = []
        if cur:
            groups.append(" ".join(cur))
        full = " ".join(groups)
        kind = "quote"
        for lut, cls in CALLOUT_PREFIXES:
            # look for bold label at the start, e.g. **نکته:** or **نکته:**
            if re.match(r"^\*\*" + re.escape(lut) + r"[^*]*\*\*", full):
                kind = cls
                break
        cls = f"md-callout md-callout-{kind}" if kind != "quote" else "md-quote"
        paras = "".join(f"<p>{inline(g)}</p>" for g in groups)
        return f'<blockquote class="{cls}">{paras}</blockquote>\n'

    def list_block(self, lines, start=0):
        """Parse a list beginning at lines[start]. Returns (html, next_index)."""
        n = len(lines)
        m0 = self._list_marker(lines[start])
        base, ordered = m0[0], m0[1]
        items = []  # each item: {'lines': [...], 'children': [...]}
        i = start
        while i < n:
            line = lines[i]
            if not line.strip():
                j = i + 1
                while j < n and not lines[j].strip():
                    j += 1
                if j >= n:
                    break
                mj = self._list_marker(lines[j])
                ind_j = len(lines[j]) - len(lines[j].lstrip())
                if mj and mj[0] == base:
                    i = j
                    continue
                if items and ind_j > base:
                    items[-1]["lines"].append("")
                    i = j
                    continue
                break
            # a new block (heading, fence, quote, directive, image, rule) always
            # ends the list, even when the author left no blank line before it
            if (re.match(r"^#{1,6}\s+", line) or re.match(r"^\s*```", line)
                    or line.lstrip().startswith(">") or line.startswith("@@")
                    or re.match(r"^!\[[^\]]*\]\([^)]+\)\s*$", line) or _is_hr(line)):
                break
            m = self._list_marker(line)
            indent = len(line) - len(line.lstrip())
            if m and m[0] == base:
                items.append({"lines": [m[2]], "children": []})
                i += 1
                continue
            if items and indent > base:
                # collect the entire indented subtree belonging to this item
                sub = []
                while i < n:
                    l2 = lines[i]
                    if not l2.strip():
                        j = i + 1
                        while j < n and not lines[j].strip():
                            j += 1
                        if j < n and len(lines[j]) - len(lines[j].lstrip()) > base:
                            sub.append("")
                            i += 1
                            continue
                        break
                    if len(l2) - len(l2.lstrip()) > base:
                        sub.append(l2)
                        i += 1
                    else:
                        break
                indents = [len(s) - len(s.lstrip()) for s in sub if s.strip()]
                shift = min(indents) if indents else 0
                ded = [(s[shift:] if len(s) >= shift else s) for s in sub]
                first_nb = next((s for s in ded if s.strip()), "")
                if self._list_marker(first_nb):
                    sub_html, _ = self.list_block(ded, 0)
                    items[-1]["children"].append(sub_html)
                else:
                    items[-1]["lines"].extend(s.strip() for s in ded if s.strip())
                continue
            if items and m and m[0] < base:
                break
            if items and not m:
                items[-1]["lines"].append(line.strip())
                i += 1
                continue
            break
        out = []
        tag = "ol" if ordered else "ul"
        start_attr = ""
        if ordered and items:
            m0 = re.match(r"^\s*(\d+)[.)]", lines[start])
            if m0 and int(m0.group(1)) != 1:
                start_attr = f' start="{int(m0.group(1))}"'
        for it in items:
            text_lines = it["lines"]
            # support loose paragraph breaks? keep as one paragraph
            content = inline(" ".join(x for x in text_lines if x.strip()))
            children = "".join(it["children"])
            out.append(f"<li><span class=\"li-text\">{content}</span>{children}</li>")
        html_out = f"<{tag}{start_attr}>" + "".join(out) + f"</{tag}>\n"
        return html_out, i

    def _list_marker(self, line):
        m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
        if not m:
            return None
        indent = len(m.group(1).replace("\t", "    "))
        ordered = bool(re.match(r"^\d", m.group(2)))
        return indent, ordered, m.group(3)

    def _collect_indented(self, lines, i, min_indent):
        sub = []
        n = len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                # include blank only if more indented content follows
                j = i + 1
                while j < n and not lines[j].strip():
                    j += 1
                if j < n and len(lines[j]) - len(lines[j].lstrip()) >= min_indent:
                    sub.append("")
                    i += 1
                    continue
                break
            ind = len(line) - len(line.lstrip())
            if ind >= min_indent or self._list_marker(line):
                sub.append(line)
                i += 1
            else:
                break
        return sub, i

    def image_block(self, alt, src, title=""):
        src = src.strip()
        if not re.match(r"^(?:assets/|\.\./|\./)?[\w./-]+\.(?:jpg|jpeg|png|gif|webp|svg)$", src, re.I):
            return f"<p>{esc(alt)}</p>\n"
        cap = inline(alt) if alt.strip() else ""
        cls = "md-figure" if alt.strip() else "md-figure md-figure--plain"
        figcap = f"<figcaption>{cap}</figcaption>" if cap else ""
        return (f'<figure class="{cls}"><img src="{attr(src)}" alt="{attr(alt)}" '
                f'loading="lazy" decoding="async">{figcap}</figure>\n')

    def directive(self, line):
        body = line.strip()[2:]
        name, _, rest = body.partition(" ")
        rest = rest.strip()
        if name == "label":
            return f'<div class="listing-label">{inline(rest)}</div>\n'
        if name == "formula":
            return f'<div class="formula-box" dir="ltr">{inline(rest)}</div>\n'
        if name == "proto":
            label, sep, code = rest.partition("|||")
            label = label.strip(); code = code.strip()
            lab = f'<div class="proto-label">{inline(label)}</div>' if label and sep else ""
            if not sep:
                code = rest
            return (f'<div class="proto-box" dir="ltr">{lab}'
                    f'<pre><code>{esc(code)}</code></pre></div>\n')
        return ""

    # ---------- main ----------
    def render(self, text):
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        lines = text.split("\n")
        out = []
        i = 0
        n = len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            # fenced code
            fm = _is_fence(line)
            if re.match(r"^\s*```", line):
                lang = ""
                if fm:
                    lang = fm.group(1)
                elif line.strip().startswith("```"):
                    lang = line.strip()[3:].strip()
                i += 1
                code_lines = []
                while i < n and not re.match(r"^\s*```+\s*$", lines[i]):
                    code_lines.append(lines[i])
                    i += 1
                if i < n:
                    i += 1  # consume closing fence
                out.append(self.code_block(lang, code_lines))
                continue
            # standalone image block
            im = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)\s*$", line)
            if im:
                out.append(self.image_block(im.group(1), im.group(2)))
                i += 1
                continue
            # custom directives
            if line.startswith("@@"):
                out.append(self.directive(line))
                i += 1
                continue
            # heading
            if re.match(r"^#{1,6}\s+", line):
                out.append(self.heading(line))
                i += 1
                continue
            # hr
            if _is_hr(line):
                out.append("<hr>\n")
                i += 1
                continue
            # blockquote
            if line.lstrip().startswith(">"):
                q_lines = []
                while i < n and lines[i].lstrip().startswith(">"):
                    q_lines.append(lines[i])
                    i += 1
                out.append(self.blockquote(q_lines))
                continue
            # table
            if "|" in line and i + 1 < n and _is_table_sep(lines[i + 1]):
                rows = [line, lines[i + 1]]
                i += 2
                while i < n and lines[i].strip() and "|" in lines[i]:
                    rows.append(lines[i])
                    i += 1
                out.append(self.table(rows))
                continue
            # list
            if self._list_marker(line):
                list_html, i = self.list_block(lines, i)
                out.append(list_html)
                continue
            # paragraph: collect until blank or block start
            para_lines = [line]
            i += 1
            while i < n and lines[i].strip():
                nxt = lines[i]
                if (re.match(r"^#{1,6}\s+", nxt) or nxt.lstrip().startswith(">")
                        or re.match(r"^\s*```", nxt) or self._list_marker(nxt)
                        or nxt.startswith("@@") or re.match(r"^!\[[^\]]*\]\([^)]+\)\s*$", nxt)
                        or ("|" in nxt and i + 1 < n and _is_table_sep(lines[i + 1]))
                        or (i > 0 and ("|" in lines[i - 1]) and _is_table_sep(nxt))):
                    break
                para_lines.append(nxt)
                i += 1
            out.append(self.para(para_lines))
        return "".join(out)


def md_to_html(text):
    """Return (html_body, headings, title).

    headings: list of (level, id, plain_text)
    title: text of first level-1 heading (if any)
    """
    r = _Renderer()
    body = r.render(text)
    heads = [(lvl, hid, _plain(raw)) for lvl, hid, raw in r.headings]
    return body, heads, _plain(r.title)


def strip_first_h1(text):
    """Remove a leading level-1 heading line (used when composing multi-part docs)."""
    lines = text.lstrip("\ufeff").split("\n")
    for idx, ln in enumerate(lines):
        if ln.strip():
            if re.match(r"^#\s+", ln):
                return "\n".join(lines[idx + 1:])
            break
    return text


if __name__ == "__main__":
    import sys
    p = sys.argv[1]
    with open(p, encoding="utf-8") as fh:
        h, hd, ti = md_to_html(fh.read())
    print(f"title: {ti}\nheadings: {len(hd)}\nchars: {len(h)}")
    for x in hd:
        print(x)
