# Propuesta Funcional: Integración Logística Odoo 20 – Fastrak

**Objetivo:** Automatizar y centralizar la gestión de despachos con Fastrak directamente desde los albaranes de entrega (`stock.picking`) en Odoo 20, eliminando la carga manual de datos en portales externos y brindando visibilidad en tiempo real sobre el estado de cada envío.

---

## 1. Alcance de la Solución

La integración cubrirá el ciclo completo de despacho dentro de Odoo:

1. **Generación de Guía de Despacho:** Creación del envío en Fastrak a partir de los datos del pedido/albarán en Odoo.
2. **Registro y Trazabilidad:** Almacenamiento automático del número de guía y vínculo directo con el albarán correspondiente.
3. **Impresión de Etiquetas:** Descarga e impresión inmediata de la etiqueta oficial de Fastrak desde el mismo formulario de entrega.
4. **Seguimiento de Estados (Tracking):** Actualización periódica y automática del estado del paquete hasta su entrega final.

---

## 2. Flujo Operativo (Paso a Paso)

### Paso 1: Preparación del Despacho en Odoo
* El equipo de depósito prepara la mercadería en el albarán de salida (`stock.picking`) de manera habitual.
* Se verifica la dirección de entrega del cliente, teléfono de contacto, peso total y cantidad de bultos.

### Paso 2: Creación de la Guía en Fastrak
* Desde el albarán en Odoo, el operador presiona el botón **"Generar Guía Fastrak"** (o bien se dispara automáticamente al validar el despacho, según preferencia operativa).
* Odoo envía de forma segura los datos del remitente, destinatario y bultos a Fastrak.
* **Resultado:** Fastrak responde con el número de guía oficial, el cual queda guardado automáticamente en el albarán de Odoo y registrado en el historial de actividad (*chatter*).

### Paso 3: Impresión de Etiquetas
* Una vez generada la guía, se habilita el botón **"Imprimir Etiqueta Fastrak"** en la cabecera del albarán.
* Al presionarlo, el operador obtiene la etiqueta lista para imprimir (en formato PDF estándar o formato térmico ZPL según las impresoras del depósito) sin salir de Odoo.
* La etiqueta queda adjunta al albarán por si se requiere una reimpresión posterior.

### Paso 4: Seguimiento del Envío (Tracking)
* Odoo mantiene sincronizado el estado de cada despacho activo con Fastrak (por ejemplo: *Creado*, *En tránsito*, *En reparto*, *Entregado*, *Con incidencia*).
* Dentro de una pestaña dedicada **"Fastrak"** en el albarán, cualquier usuario autorizado (Logística, Atención al Cliente, Ventas) puede consultar:
  * Estado actual del envío.
  * Fecha y hora de última actualización.
  * Historial cronológico de movimientos del paquete.
* Adicionalmente, cada cambio relevante queda registrado en la mensajería del albarán para facilitar la auditoría y el soporte postventa.

---

## 3. Cambios Visibles en Odoo

* **Configuración General:** Pantalla de ajustes para administrar credenciales de acceso a Fastrak y alternar entre entorno de pruebas (*Sandbox*) y *Producción*.
* **Formulario de Albarán de Salida:**
  * Nuevos botones de acción rápida: *Generar Guía Fastrak*, *Imprimir Etiqueta* y *Actualizar Estado*.
  * Campo visible con el **Número de Guía** (buscable desde el listado general de entregas).
  * Nueva pestaña **Fastrak** con el detalle de bultos, estado actual e historial de eventos de seguimiento.

---

## 4. Puntos a Validar y Definir con el Cliente

Para ajustar la implementación a la operatoria diaria de la empresa, necesitamos confirmar los siguientes puntos:

1. **Momento de generación de la guía:**
   * *Opción A:* Manual mediante botón en el albarán (recomendado si el peso o bultos se ajustan al embalar).
   * *Opción B:* Automática al validar el albarán.
2. **Formato de impresión de etiquetas:**
   * ¿Utilizan impresoras láser/chorro de tinta (hoja A4 / A6 en PDF) o impresoras térmicas de etiquetas (formato ZPL, ej. Zebra)?
3. **Gestión de múltiples bultos:**
   * Cuando un mismo pedido sale en más de una caja/bulto, ¿se genera una guía única multibulto o una guía independiente por cada paquete?
4. **Datos obligatorios de destinatarios:**
   * Confirmar qué campos exige Fastrak para cotizar/despachar en su cuenta (ej. código postal normalizado, localidad/partido, teléfono móvil obligatorio, DNI/CUIT del receptor).
5. **Credenciales y Documentación API:**
   * Contar con el acceso al entorno de pruebas (*Sandbox*) y la documentación técnica de la API de Fastrak correspondiente a su cuenta comercial.

---

## 5. Entregables del Proyecto

* Módulo personalizado `delivery_fastrak` compatible con **Odoo 20**.
* Configuración en ambiente de pruebas y validación de circuitos end-to-end (creación de guía, descarga de etiqueta y simulación de estados).
* Puesta en marcha en ambiente productivo y capacitación breve al equipo de depósito y atención al cliente.


## Docuemntacion 
tms-openapi.json
tenes codigo odoo20 en /opt/odoo/20
La isntalacion donde lo  vamos instalar no esta aca
