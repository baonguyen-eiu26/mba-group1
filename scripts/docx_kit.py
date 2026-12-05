"""Helpers that write paragraphs and tables in the group's Word format (Google-Docs export templates)."""
import copy, re
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

COMMENT_RELS = ("comments", "commentsExtended", "commentsIds", "commentsExtensible", "people")


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


class Kit:
    def __init__(self, template, keep, body_sz, cell_sz, cell_line=240, cell_after=0, first_col_fill=None,
                 header_fill="1f3864"):
        self.doc = Document(template)
        self.body_sz, self.cell_sz = body_sz, cell_sz
        self.cell_line, self.cell_after, self.first_col_fill, self.header_fill = cell_line, cell_after, first_col_fill, header_fill
        body = self.doc.element.body
        # the first section (cover/body) carries the footer; Google's export puts it in a paragraph-level sectPr
        first = next((s for s in body.iter(qn("w:sectPr")) if s.find(qn("w:footerReference")) is not None), None)
        if first is not None and first.getparent() is not body:
            last = body.find(qn("w:sectPr")); new = copy.deepcopy(first)
            t = new.find(qn("w:type"))
            if t is not None: new.remove(t)
            body.replace(last, new)
        for i, el in enumerate(list(body.iterchildren())):
            if i >= keep and el.tag != qn("w:sectPr"):
                body.remove(el)
        # drop every comment anchor in what is kept, and the comment parts themselves
        for e in list(body.iter(qn("w:commentRangeStart"))) + list(body.iter(qn("w:commentRangeEnd"))):
            e.getparent().remove(e)
        for e in list(body.iter(qn("w:commentReference"))):
            r = e.getparent(); r.getparent().remove(r)
        for rid, rel in list(self.doc.part.rels.items()):
            if rel.reltype.rsplit("/", 1)[-1] in COMMENT_RELS:
                del self.doc.part.rels[rid]
        self.bullet_id = self._find_num("bullet", ("•", "●"))

    def _find_num(self, fmt, prefer=()):
        num = self.doc.part.numbering_part.element
        abs_fmt = {}
        for a in num.findall(qn("w:abstractNum")):
            lvl = a.find(qn("w:lvl"))
            f = lvl.find(qn("w:numFmt"))
            t = lvl.find(qn("w:lvlText"))
            abs_fmt[a.get(qn("w:abstractNumId"))] = (f.get(qn("w:val")) if f is not None else None,
                                                     t.get(qn("w:val")) if t is not None else None)
        nums = [(n.get(qn("w:numId")), abs_fmt.get(n.find(qn("w:abstractNumId")).get(qn("w:val")), (None, None)))
                for n in num.findall(qn("w:num"))]
        for sym in prefer:
            for nid, (f, t) in nums:
                if f == fmt and t == sym: return nid
        for nid, (f, t) in nums:
            if f == fmt: return nid

    # ---------- runs ----------
    def _run(self, p, text, sz, bold=False, italic=False, color=None):
        r = _el("w:r"); rpr = _el("w:rPr")
        rpr.append(_el("w:rFonts", **{"w:ascii": "Arial", "w:hAnsi": "Arial", "w:cs": "Arial", "w:eastAsia": "Arial"}))
        if bold: rpr.append(_el("w:b")); rpr.append(_el("w:bCs"))
        if italic: rpr.append(_el("w:i")); rpr.append(_el("w:iCs"))
        if color: rpr.append(_el("w:color", **{"w:val": color}))
        if sz: rpr.append(_el("w:sz", **{"w:val": sz})); rpr.append(_el("w:szCs", **{"w:val": sz}))
        r.append(rpr)
        t = _el("w:t"); t.text = text; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve"); r.append(t)
        p.append(r)

    def _runs(self, p, text, sz, italic=False, color=None, bold_all=False):
        for k, part in enumerate(re.split(r"\*\*", text)):
            if part:
                self._run(p, part, sz, bold=bold_all or k % 2 == 1, italic=italic, color=color)

    def _p(self, after=120, before=0, line=276, jc=None, num=None, ind=None, keep_next=False, style=None):
        p = _el("w:p"); ppr = _el("w:pPr")
        if style: ppr.append(_el("w:pStyle", **{"w:val": style}))
        if keep_next: ppr.append(_el("w:keepNext"))
        if num:
            np_ = _el("w:numPr"); np_.append(_el("w:ilvl", **{"w:val": 0})); np_.append(_el("w:numId", **{"w:val": num})); ppr.append(np_)
        sp = {"w:after": after, "w:before": before}
        if line: sp.update({"w:line": line, "w:lineRule": "auto"})
        ppr.append(_el("w:spacing", **sp))
        if ind: ppr.append(_el("w:ind", **ind))
        if jc: ppr.append(_el("w:jc", **{"w:val": jc}))
        p.append(ppr)
        self.doc.element.body.insert(len(self.doc.element.body) - 1, p)
        return p

    # ---------- blocks ----------
    def h(self, text, level=1):
        p = self._p(after=0, line=None, style=f"Heading{level}", keep_next=True)
        ppr = p.find(qn("w:pPr")); ppr.remove(ppr.find(qn("w:spacing")))
        self._run(p, text, None)

    def para(self, text, jc="both", after=120, sz=None, italic=False, color=None, keep_next=False):
        p = self._p(after=after, jc=jc, keep_next=keep_next)
        self._runs(p, text, sz or self.body_sz, italic=italic, color=color)

    def bullet(self, text, after=60):
        p = self._p(after=after, num=self.bullet_id, ind={"w:left": 400, "w:hanging": 280}, jc="both")
        self._runs(p, text, self.body_sz)

    def caption(self, text):
        p = self._p(after=160, before=60, line=None)
        self._run(p, text, 18, italic=True, color="595959")

    def note(self, text, after=160):
        p = self._p(after=after, before=40, line=None)
        self._runs(p, text, 16, color="595959")

    def small(self, text, after=40):
        p = self._p(after=after, line=None, jc="left")
        self._runs(p, text, 18)

    def page_break(self):
        p = self._p(after=0, line=None)
        r = _el("w:r"); r.append(_el("w:br", **{"w:type": "page"})); p.append(r)

    def picture(self, path, width_cm):
        p = self._p(after=0, before=120, line=None, jc="center", keep_next=True)
        from docx.text.paragraph import Paragraph
        Paragraph(p, self.doc._body).add_run().add_picture(path, width=Cm(width_cm))

    def table(self, rows, widths, header=True, first_bold=True, right=(), bold_rows=(), fill_rows=None, sz=None):
        sz = sz or self.cell_sz
        tbl = _el("w:tbl"); tp = _el("w:tblPr")
        tp.append(_el("w:tblW", **{"w:w": sum(widths), "w:type": "dxa"}))
        b = _el("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            b.append(_el(f"w:{side}", **{"w:val": "single", "w:sz": 4, "w:space": 0, "w:color": "bfbfbf"}))
        tp.append(b); tp.append(_el("w:tblLayout", **{"w:type": "fixed"}))
        tbl.append(tp)
        g = _el("w:tblGrid")
        for w in widths: g.append(_el("w:gridCol", **{"w:w": w}))
        tbl.append(g)
        fill_rows = fill_rows or {}
        for ri, row in enumerate(rows):
            tr = _el("w:tr"); trp = _el("w:trPr"); trp.append(_el("w:cantSplit"))
            if header and ri == 0: trp.append(_el("w:tblHeader"))
            tr.append(trp)
            for ci, (txt, w) in enumerate(zip(row, widths)):
                tc = _el("w:tc"); tcp = _el("w:tcPr"); tcp.append(_el("w:tcW", **{"w:w": w, "w:type": "dxa"}))
                fill = None
                if header and ri == 0: fill = self.header_fill
                elif ri in fill_rows: fill = fill_rows[ri]
                elif ci == 0 and self.first_col_fill and first_bold: fill = self.first_col_fill
                if fill: tcp.append(_el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": fill}))
                m = _el("w:tcMar")
                for side, v in (("top", 40), ("left", 80), ("bottom", 40), ("right", 80)):
                    m.append(_el(f"w:{side}", **{"w:w": v, "w:type": "dxa"}))
                tcp.append(m); tc.append(tcp)
                p = _el("w:p"); ppr = _el("w:pPr")
                ppr.append(_el("w:spacing", **{"w:after": self.cell_after, "w:line": self.cell_line, "w:lineRule": "auto"}))
                if ci in right and not (header and ri == 0 and ci == 0): ppr.append(_el("w:jc", **{"w:val": "right"}))
                p.append(ppr)
                is_h = header and ri == 0
                bold = is_h or (first_bold and ci == 0) or ri in bold_rows
                self._runs(p, str(txt), sz, color="ffffff" if is_h else None, bold_all=bold)
                tc.append(p); tr.append(tc)
            tbl.append(tr)
        self.doc.element.body.insert(len(self.doc.element.body) - 1, tbl)

    def save(self, path):
        self.doc.core_properties.author = "Group 01"
        self.doc.core_properties.last_modified_by = "Group 01"
        self.doc.save(path)
