---
name: crear-cotizaciones
description: Crea cotizaciones, presupuestos y propuestas de precio profesionales en PDF para cualquier giro (servicios, productos, construcción, eventos, diseño, software, talleres, alimentos y más). Usa esta skill siempre que alguien pida cotizar, presupuestar, "cuánto le cobro a un cliente", armar una proforma o un quote, o actualizar una cotización anterior, aunque no mencione la palabra "cotización" ni pida un PDF.
---

# Crear cotizaciones

Ayuda a la persona a enviar una cotización clara, correcta y creíble. Quien la usa puede no saber de finanzas: habla simple, en su idioma.

## 1. Reunir datos

Aprovecha primero todo lo que ya dijo o adjuntó (mensajes del cliente, lista de precios, cotización anterior, logo). Luego pregunta lo que falte en **un solo mensaje corto**.

Imprescindible:
- Quién cotiza (nombre o negocio y un contacto)
- Para quién (cliente)
- Qué se cotiza, con cantidades y precios
- Moneda
- Impuestos: cuál, qué porcentaje y si los precios ya lo incluyen

Opcional (propón un valor y dilo, no frenes por esto): vigencia (15 días), anticipo, forma de pago, tiempo de entrega, qué no incluye, logo, color de marca.

Nunca inventes precios, impuestos, datos de contacto ni cuentas bancarias: una cotización compromete a quien la envía. Si pide ayuda para poner precio, lee la sección "Calcular el precio" de `references/industrias.md` y calcula con sus números.

No asumas el país ni la tasa de impuesto. Si dudas de una tasa o requisito fiscal, pide que lo confirme con su contador. Una cotización no es una factura.

## 2. Adaptar al giro

Lee en `references/industrias.md` solo el apartado que corresponda (o "Otro giro"). Indica qué detalles y condiciones suelen evitar malentendidos. Sugiere los que falten; no los agregues como hechos sin confirmación.

## 3. Generar el PDF

Escribe los datos en un archivo JSON y ejecuta:

```bash
python scripts/generar_cotizacion.py datos.json cotizacion.pdf
```

(Usa la ruta del script dentro de la carpeta de esta skill.) El script hace todos los cálculos e imprime los totales: usa esas cifras, no sumes a mano.

Requiere `reportlab`. Si el script dice que falta, instálalo tú con `python3 -m pip install reportlab`. Si el sistema lo bloquea (`externally-managed-environment`), crea un entorno virtual dentro de la carpeta de la skill (`python3 -m venv .venv && .venv/bin/pip install reportlab`) y ejecuta el script con `.venv/bin/python`. Si no hay forma de instalarlo, sigue con la cotización en texto (ver abajo) y explícale a la persona en una línea por qué no hay PDF.

```json
{
  "numero": "COT-001",
  "fecha": "2026-01-15",
  "vigencia_dias": 15,
  "moneda": "$",
  "formato_numero": "1,234.56",
  "color": "#1F3A5F",
  "logo": "logo.png",
  "emisor": {"nombre": "Mi Negocio", "datos": ["correo@ejemplo.com", "Tel. 0000-0000"]},
  "cliente": {"nombre": "Cliente", "datos": ["Atención: Ana"]},
  "titulo": "Remodelación de cocina",
  "introduccion": "Texto breve opcional.",
  "items": [
    {"descripcion": "Instalación", "detalle": "Incluye materiales menores", "cantidad": 2, "unidad": "día", "precio_unitario": 150, "descuento_pct": 0}
  ],
  "opcionales": [{"descripcion": "Extra no incluido en el total", "cantidad": 1, "precio_unitario": 50}],
  "descuento_pct": 0,
  "impuestos": [{"nombre": "IVA", "pct": 12}],
  "precios_incluyen_impuestos": false,
  "anticipo_pct": 50,
  "condiciones": {"Forma de pago": "...", "Tiempo de entrega": "...", "No incluye": "..."}
}
```

- Solo son obligatorios `moneda`, `emisor`, `cliente` e `items`. Omite lo que no aplique.
- `formato_numero`: `"1,234.56"` (México, Centroamérica, Perú, por defecto) o `"1.234,56"` (Argentina, Colombia, Chile, Uruguay, España y otros). Usa el que corresponda al país de quien cotiza; si no lo sabes, pregúntalo junto con la moneda.
- Una retención va como impuesto con `pct` negativo (solo si los precios no incluyen impuestos).
- Los opcionales se muestran con el mismo criterio de impuestos que los demás precios.
- Para otro idioma, traduce los textos con `"etiquetas"` (claves en `ETIQUETAS` dentro del script).
- La fuente cubre español, inglés y símbolos como $, €, £, Q, S/. Para otros símbolos usa el código de moneda (CRC, PYG).

Si no puedes ejecutar código, entrega la cotización como texto ordenado con las mismas secciones y muestra las operaciones.

## 4. Revisar y entregar

Abre o revisa el PDF antes de entregarlo. Luego da:
1. El archivo y el total.
2. Los supuestos que tomaste, en pocas líneas.
3. Un mensaje corto para enviarlo al cliente por WhatsApp o correo.

Si piden cambios, edita el mismo JSON y conserva el número, agregando versión (COT-001-v2).
