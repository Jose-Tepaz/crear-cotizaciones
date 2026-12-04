#!/usr/bin/env python3
"""Genera una cotización en PDF desde un JSON. Uso: generar_cotizacion.py datos.json salida.pdf"""
import json, sys
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from xml.sax.saxutils import escape

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table
except ImportError:
    sys.exit("Falta la librería reportlab. Instálala con: python3 -m pip install reportlab\n"
             "Si el sistema lo bloquea (externally-managed-environment), usa un entorno virtual:\n"
             "  python3 -m venv .venv && .venv/bin/pip install reportlab\n"
             "y ejecuta el script con .venv/bin/python")

ETIQUETAS = {
    "cotizacion": "COTIZACIÓN", "numero": "No.", "fecha": "Fecha", "valida": "Válida hasta",
    "de": "De", "para": "Para", "descripcion": "Descripción", "cantidad": "Cant.",
    "precio": "Precio unit.", "importe": "Importe", "subtotal": "Subtotal", "descuento": "Descuento",
    "incluido": "incluido", "total": "TOTAL", "anticipo": "Anticipo", "saldo": "Saldo",
    "opcionales": "Opcionales (no incluidos en el total)", "aceptacion": "Aceptado por (nombre, firma y fecha)",
}

def D(v): return Decimal(str(v))
def red(v): return v.quantize(Decimal("0.01"), ROUND_HALF_UP)

def importe(item):
    cant, precio, desc = D(item.get("cantidad", 1)), D(item["precio_unitario"]), D(item.get("descuento_pct", 0))
    if cant <= 0 or precio < 0 or not 0 <= desc <= 100:
        sys.exit(f"Error: cantidad, precio o descuento inválido en '{item.get('descripcion')}'")
    return red(cant * precio * (1 - desc / 100))

def calcular(d):
    if not d.get("items"):
        sys.exit("Error: la cotización necesita al menos un ítem")
    subtotal = sum((importe(i) for i in d["items"]), Decimal(0))
    pct_desc = D(d.get("descuento_pct", 0))
    if not 0 <= pct_desc <= 100:
        sys.exit("Error: descuento_pct debe estar entre 0 y 100")
    descuento = red(subtotal * pct_desc / 100)
    base = subtotal - descuento
    imps = d.get("impuestos", [])
    incluidos = d.get("precios_incluyen_impuestos", False)
    if incluidos:
        if any(D(i["pct"]) < 0 for i in imps):
            sys.exit("Error: las retenciones requieren precios_incluyen_impuestos = false")
        suma = sum((D(i["pct"]) for i in imps), Decimal(0))
        neto = base / (1 + suma / 100)
        montos = [red(neto * D(i["pct"]) / 100) for i in imps]
        total = base
    else:
        montos = [red(base * D(i["pct"]) / 100) for i in imps]
        total = base + sum(montos, Decimal(0))
    pct_ant = D(d.get("anticipo_pct", 0))
    if not 0 <= pct_ant <= 100:
        sys.exit("Error: anticipo_pct debe estar entre 0 y 100")
    anticipo = red(total * pct_ant / 100)
    return {"subtotal": subtotal, "descuento": descuento, "impuestos": list(zip(imps, montos)),
            "incluidos": incluidos, "total": total, "anticipo": anticipo, "saldo": total - anticipo}

def generar(d, salida, carpeta):
    L = {**ETIQUETAS, **d.get("etiquetas", {})}
    c = calcular(d)
    color = colors.HexColor(d.get("color", "#1F3A5F"))
    gris = colors.HexColor("#666666")
    base = ParagraphStyle("b", fontName="Helvetica", fontSize=9.5, leading=13)
    chico = ParagraphStyle("c", parent=base, fontSize=8.5, leading=11, textColor=gris)
    der = ParagraphStyle("d", parent=base, alignment=2)
    h1 = ParagraphStyle("h", parent=der, fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=color)
    neg = ParagraphStyle("n", parent=base, fontName="Helvetica-Bold")
    sec = ParagraphStyle("s", parent=neg, fontSize=11, textColor=color, spaceBefore=10, spaceAfter=4)
    blanco = ParagraphStyle("w", parent=neg, textColor=colors.white)
    blanco_d = ParagraphStyle("wd", parent=blanco, alignment=2)

    P = lambda t, s=base: Paragraph(escape(str(t)).replace("\n", "<br/>"), s)
    formato = d.get("formato_numero", "1,234.56")
    if formato not in ("1,234.56", "1.234,56"):
        sys.exit('Error: formato_numero debe ser "1,234.56" o "1.234,56"')
    def dinero(v):
        signo = "-" if v < 0 else ""
        num = f"{abs(v):,.2f}"
        if formato == "1.234,56":
            num = num.replace(",", "_").replace(".", ",").replace("_", ".")
        return f"{signo}{d['moneda']} {num}"

    doc = SimpleDocTemplate(str(salida), pagesize=letter, leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=16*mm, title=f"{L['cotizacion']} {d.get('numero','')}")
    W = doc.width - 12  # el marco de reportlab tiene 6 pt de margen interno por lado
    sin_borde = [("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 0)]

    izq = P(d["emisor"]["nombre"], ParagraphStyle("e", parent=neg, fontSize=15, leading=19))
    if d.get("logo"):
        ruta = carpeta / d["logo"]
        if not ruta.is_file():
            sys.exit(f"Error: no encuentro el logo {ruta}")
        w, h = ImageReader(str(ruta)).getSize()
        k = min(50*mm / w, 22*mm / h)
        izq = Image(str(ruta), w*k, h*k, hAlign="LEFT")
    fecha = date.fromisoformat(d["fecha"]) if d.get("fecha") else date.today()
    vence = fecha + timedelta(days=int(d.get("vigencia_dias", 15)))
    meta = [P(L["cotizacion"], h1)]
    if d.get("numero"):
        meta.append(P(f"{L['numero']} {d['numero']}", der))
    meta += [P(f"{L['fecha']}: {fecha:%d/%m/%Y}", der), P(f"{L['valida']}: {vence:%d/%m/%Y}", der)]
    flujo = [Table([[izq, meta]], colWidths=[W*.55, W*.45], style=sin_borde), Spacer(1, 14)]

    def parte(etq, p):
        return [P(etq, chico), P(p["nombre"], neg)] + [P(x, base) for x in p.get("datos", [])]
    flujo.append(Table([[parte(L["de"], d["emisor"]), parte(L["para"], d["cliente"])]], colWidths=[W*.5]*2, style=sin_borde))
    if d.get("titulo"):
        flujo.append(P(d["titulo"], sec))
    if d.get("introduccion"):
        flujo.append(P(d["introduccion"]))
    flujo.append(Spacer(1, 8))

    def tabla(items):
        filas = [[P(L["descripcion"], blanco), P(L["cantidad"], blanco_d), P(L["precio"], blanco_d), P(L["importe"], blanco_d)]]
        for i in items:
            celda = [P(i["descripcion"])]
            if i.get("detalle"):
                celda.append(P(i["detalle"], chico))
            if D(i.get("descuento_pct", 0)):
                celda.append(P(f"{L['descuento']}: {i['descuento_pct']}%", chico))
            cant = f"{i.get('cantidad', 1)} {i.get('unidad', '')}".strip()
            filas.append([celda, P(cant, der), P(dinero(D(i["precio_unitario"])), der), P(dinero(importe(i)), der)])
        return Table(filas, colWidths=[W*.50, W*.14, W*.18, W*.18], repeatRows=1, style=[
            ("BACKGROUND", (0,0), (-1,0), color), ("VALIGN", (0,0), (-1,-1), "TOP"),
            ("LINEBELOW", (0,1), (-1,-1), .4, colors.HexColor("#DDDDDD")),
            ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5)])
    flujo += [tabla(d["items"]), Spacer(1, 8)]

    res = []
    if c["descuento"] or (c["impuestos"] and not c["incluidos"]):
        res.append((L["subtotal"], c["subtotal"]))
    if c["descuento"]:
        res.append((f"{L['descuento']} ({d['descuento_pct']}%)", -c["descuento"]))
    if not c["incluidos"]:
        res += [(f"{i['nombre']} ({i['pct']}%)", m) for i, m in c["impuestos"]]
    filas = [[P(a, der), P(dinero(b), der)] for a, b in res]
    n = len(filas)
    filas.append([P(L["total"], blanco_d), P(dinero(c["total"]), blanco_d)])
    if c["incluidos"]:
        filas += [[P(f"{i['nombre']} {i['pct']}% {L['incluido']}", der), P(dinero(m), der)] for i, m in c["impuestos"]]
    if c["anticipo"]:
        filas += [[P(f"{L['anticipo']} ({d['anticipo_pct']}%)", der), P(dinero(c["anticipo"]), der)],
                  [P(L["saldo"], der), P(dinero(c["saldo"]), der)]]
    flujo.append(Table(filas, colWidths=[W*.32, W*.18], hAlign="RIGHT", style=[("BACKGROUND", (0,n), (-1,n), color)]))

    if d.get("opcionales"):
        flujo += [P(L["opcionales"], sec), tabla(d["opcionales"])]
    for titulo, texto in d.get("condiciones", {}).items():
        flujo += [P(titulo, sec), P(texto)]
    flujo += [Spacer(1, 36), Table([[P(L["aceptacion"], chico)]], colWidths=[W*.5], hAlign="LEFT",
                                   style=[("LINEABOVE", (0,0), (-1,0), .6, gris), ("LEFTPADDING", (0,0), (-1,-1), 0)])]
    doc.build(flujo)
    return c

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    entrada = Path(sys.argv[1])
    c = generar(json.loads(entrada.read_text(encoding="utf-8")), Path(sys.argv[2]), entrada.parent)
    for k in ("subtotal", "descuento", "total", "anticipo", "saldo"):
        print(f"{k}: {c[k]:.2f}")
    for i, m in c["impuestos"]:
        print(f"{i['nombre']} {i['pct']}%: {m:.2f}")
