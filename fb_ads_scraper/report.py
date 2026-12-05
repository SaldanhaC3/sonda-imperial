"""Relatório HTML de uma coleta, pronto para enviar a um cliente ou imprimir em PDF."""

from collections import Counter
from datetime import date
from html import escape

from .scoring import force_score


def dest_bucket(link):
    if not link:
        return "sem link"
    link = link.lower()
    if "wa.me" in link or "whatsapp" in link:
        return "WhatsApp"
    if "instagram.com" in link:
        return "Instagram"
    if "facebook.com" in link or "fb.me" in link:
        return "Facebook"
    return "site próprio"


def _rows(counter, n=8):
    return "".join(f"<tr><td>{escape(str(k))}</td><td>{v}</td></tr>" for k, v in counter.most_common(n))


def build_report(ads, term, diff=None):
    """Retorna o HTML do relatório. `diff` é o dict de comparação com a coleta anterior."""
    for ad in ads:
        if ad.get("force_score") is None:
            ad.update(force_score(ad))
    scored = sorted((a for a in ads if a.get("force_score") is not None),
                    key=lambda a: a["force_score"], reverse=True)
    pages = Counter(a.get("page_name") or "?" for a in ads)
    ctas = Counter(a.get("cta_text") or a.get("cta_type") or "sem CTA" for a in ads)
    dests = Counter(dest_bucket(a.get("link_url")) for a in ads)
    fmts = Counter("carrossel" if a.get("cards") else "vídeo" if a.get("videos")
                   else "imagem" if a.get("images") else "outro" for a in ads)
    strong = [a for a in scored if a["force_score"] >= 45]

    cards = []
    for a in scored[:12]:
        body = (a.get("ad_body") or "")[:400]
        lib = f"https://www.facebook.com/ads/library/?id={escape(str(a.get('ad_archive_id')))}"
        cards.append(f"""
        <div class="ad">
          <div class="head"><b>{escape(a.get('page_name') or '?')}</b>
            <span class="score">{a['force_score']} · {escape(a.get('force_tier') or '')}</span></div>
          <div class="meta">{a.get('days_running')} dias no ar · {a.get('collation_count') or 1} variações ·
            CTA: {escape(a.get('cta_text') or a.get('cta_type') or '-')}</div>
          {f"<b>{escape(a['ad_title'])}</b>" if a.get('ad_title') else ''}
          <p>{escape(body)}</p>
          <a href="{lib}">Ver na Biblioteca de Anúncios</a>
        </div>""")

    diff_html = ""
    if diff:
        gone = f", {diff['gone']} saíram do ar" if diff.get("gone") is not None else ""
        diff_html = f"<p><b>Desde a coleta anterior:</b> {diff['new']} anúncios novos{gone}.</p>"

    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Relatório de anúncios: {escape(term)}</title>
<style>
body{{font-family:system-ui,Segoe UI,sans-serif;max-width:900px;margin:32px auto;padding:0 20px;color:#1d1d1f;line-height:1.5}}
h1{{margin-bottom:0}} .sub{{color:#666;margin-top:4px}}
.kpis{{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}}
.kpi{{border:1px solid #ddd;border-radius:8px;padding:10px 16px}} .kpi b{{font-size:1.4em;display:block}}
.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}}
table{{width:100%;border-collapse:collapse}} td{{border-bottom:1px solid #eee;padding:4px 0}} td+td{{text-align:right}}
.ad{{border:1px solid #ddd;border-radius:8px;padding:12px 16px;margin:12px 0;break-inside:avoid}}
.head{{display:flex;justify-content:space-between}} .score{{color:#a15c00;font-weight:600}}
.meta{{color:#666;font-size:.9em}} p{{white-space:pre-wrap}}
</style></head><body>
<h1>Anúncios de "{escape(term)}"</h1>
<p class="sub">Biblioteca de Anúncios da Meta · coleta analisada em {date.today().strftime('%d/%m/%Y')}</p>
<div class="kpis">
  <div class="kpi"><b>{len(ads)}</b>anúncios</div>
  <div class="kpi"><b>{len(pages)}</b>anunciantes</div>
  <div class="kpi"><b>{len(strong)}</b>fortes ou lendários</div>
</div>
{diff_html}
<p>O Índice de Força (0 a 100) soma tempo no ar, número de variações do criativo e plataformas.
Anúncio que fica meses no ar e é replicado costuma estar dando resultado, mas o índice é um sinal
indireto: o Facebook não divulga gasto nem vendas.</p>
<h2>Anúncios mais fortes</h2>
{''.join(cards) or '<p>Nenhum anúncio com data de início.</p>'}
<div class="cols">
  <div><h2>Quem mais anuncia</h2><table>{_rows(pages)}</table></div>
  <div><h2>Chamadas (CTA)</h2><table>{_rows(ctas)}</table></div>
  <div><h2>Formatos</h2><table>{_rows(fmts)}</table></div>
  <div><h2>Para onde levam</h2><table>{_rows(dests)}</table></div>
</div>
</body></html>"""
