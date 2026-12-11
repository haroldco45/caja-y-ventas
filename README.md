# Caja y Ventas

**PWA gratis de Vibras Positivas HM: la caja registradora de la tienda de barrio en el celular.**
App: https://caja-y-ventas.netlify.app

Completa el paquete de la tienda digital junto con **Fiado** (cuaderno del tendero) y **Portal de Compras** (proveedores y cartera).

## Qué hace
- **Vender**: productos con foto real, búsqueda, categorías, lector de código de barras con la cámara y "Otro valor" para ventas sueltas.
- **Cobrar**: efectivo (con billetes rápidos y cálculo del cambio), Nequi, Daviplata, tarjeta, transferencia o **fiado**. Recibo por WhatsApp.
- **Inventario**: cada venta descuenta sola. Avisos de lo que se está acabando, entradas de mercancía, costo y margen por producto, inventario valorizado.
- **Pedido sugerido**: arma el pedido por proveedor con lo que se está acabando y lo manda por WhatsApp; enlace al Portal de Compras para registrar la factura.
- **Fiado**: las ventas a fiado quedan con el detalle de lo que se llevó; abonos, recordatorio por WhatsApp y botón para abrir la app Fiado.
- **Caja**: base, ventas por medio de pago, abonos, gastos, efectivo esperado vs. contado (sobra / falta), cierre del día compartible por WhatsApp e imprimible, historial de cierres y anular ventas.
- **Informes**: ventas de 7 y 30 días, ganancia y margen, lo que más se vende, lo que más deja, horas de más venta, cómo pagan y productos quietos.
- Sección **Hoy** en el encabezado con números animados y alertas, **español e inglés**, hora real de Colombia, **modo ejemplo**, respaldo/restauración, ventas a Excel (CSV), instalable y **sin internet**.

Los datos quedan en el celular (IndexedDB); no se suben a ningún servidor.

## Robot de fotos
`.github/workflows/fotos.yml` baja fotos reales (encabezado y productos de ejemplo) y arma `og-caja.jpg` con la URL de Netlify. Corre al cambiar el script, a mano y el 1.º de cada mes. Sus commits llevan `[skip netlify]` y la app lee las fotos de `raw.githubusercontent.com`, con respaldo a la copia local.

Hecha por **Vibras Positivas HM** · Caucasia, Antioquia.
