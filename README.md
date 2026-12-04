# Skill: crear cotizaciones

Una skill para Claude que convierte lo que te pide un cliente en una **cotización en PDF lista para enviar**, más un mensaje corto para mandarla por WhatsApp o correo.

Sirve para cualquier giro: servicios, productos, construcción, talleres, eventos, diseño, software, alimentos y más.

## Qué hace

1. **Toma lo que ya tienes**: el mensaje del cliente, tu lista de precios o una cotización anterior.
2. **Te pregunta solo lo que falta**, en un mensaje corto: quién cotiza, para quién, qué se cotiza, moneda e impuestos.
3. **Genera el PDF** con tu logo y tu color. Un script hace todas las cuentas (subtotal, descuentos, impuestos, anticipo y saldo): la IA redacta y la calculadora suma.
4. **Te entrega** el archivo, los supuestos que tomó y un mensaje listo para enviar.

Lo que **no** hace, a propósito: inventar precios, tasas de impuesto, datos de contacto ni cuentas bancarias. Una cotización te compromete, así que esos datos siempre salen de ti. Si no sabes cuánto cobrar, te ayuda a calcularlo con tus propios números.

## Cómo instalarla

### En Claude (claude.ai o la app de escritorio)
1. Descarga [`crear-cotizaciones.zip`](https://github.com/Jose-Tepaz/crear-cotizaciones/releases/latest/download/crear-cotizaciones.zip). No lo descomprimas; si tu Mac lo descomprime sola, haz clic derecho en la carpeta y elige "Comprimir".
2. En Claude, ve a la configuración, a la sección de **Skills**, y sube el ZIP.
3. Abre un chat nuevo y pide una cotización.

### En Claude Code
Copia la carpeta `crear-cotizaciones` a `~/.claude/skills/` (para todos tus proyectos) o a `.claude/skills/` dentro de un proyecto.

El PDF usa la librería de Python `reportlab`. Si no la tienes, Claude intentará instalarla. Si no puede, te entrega la cotización en texto con las mismas secciones.

## Pruébala

Escríbele algo así a Claude:

> Cotízame esto: un cliente me pide una cocina integral de 3 metros lineales de gabinete inferior a $120 el metro, más la instalación en $80 con 10% de descuento. Cobro 16% de IVA aparte y pido 50% de anticipo. Mi negocio es Muebles Ejemplo y el cliente es Laura Pérez.

En `ejemplos/mueblera.json` hay un ejemplo completo de los datos que usa el script.

## Formato de números

Por defecto los montos salen como `1,234.56`. Si en tu país se escribe `1.234,56` (Argentina, Colombia, Chile, Uruguay, entre otros), díselo a Claude o pon `"formato_numero": "1.234,56"`.

## Importante

- Una cotización **no es una factura**. Si tienes dudas sobre impuestos o requisitos fiscales de tu país, confírmalo con tu contador.
- Revisa siempre el PDF antes de enviarlo.

## Licencia

MIT: úsala, modifícala y compártela libremente. Ver `LICENSE`.
