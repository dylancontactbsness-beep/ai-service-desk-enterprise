# Diagramas

Diagramas del sistema **AI Service Desk Enterprise**, generados a partir de la implementación desplegada en n8n (8 workflows publicados), no de la especificación de diseño inicial.

---

## Contenido

### Mapa de arquitectura del sistema

Entregable principal del criterio *"Mapa de arquitectura"*. Documenta triggers, routers, nodos de IA, APIs externas y destinos de datos de los ocho workflows.

| Archivo | Uso |
|---|---|
| `ARQUITECTURA-SISTEMA.md` | **Documento principal.** Diagramas Mermaid que GitHub renderiza en línea, más el inventario completo de componentes en tablas |
| `arquitectura-sistema.png` | Imagen de alta resolución (200 dpi) para embeber en `Arquitectura.pdf` |
| `arquitectura-sistema.svg` | Versión vectorial escalable |
| `arquitectura-sistema.pdf` | Versión imprimible en una página |
| `arquitectura.dot` | Código fuente Graphviz, editable y versionable |

### Vistas complementarias

| Archivo | Contenido | Exportado |
|---|---|---|
| `flujo-principal-secuencia.mmd` | Secuencia end-to-end de un ticket: ruta automática frente a ruta HITL | `exportados/02_flujo_secuencia.png` |
| `ciclo-aprobacion-hitl.mmd` | Máquina de estados del ciclo de aprobación humana | `exportados/03_ciclo_hitl.png` |

---

## Cómo visualizarlos

**En GitHub.** Abrir `ARQUITECTURA-SISTEMA.md` directamente en el navegador: los bloques ` ```mermaid ` se renderizan de forma nativa, sin necesidad de descargar nada.

**Para editar el mapa de arquitectura.** El archivo fuente es `arquitectura.dot` (Graphviz). Regenerar con:

```bash
dot -Tpng -Gdpi=200 arquitectura.dot -o arquitectura-sistema.png
dot -Tsvg arquitectura.dot -o arquitectura-sistema.svg
dot -Tpdf arquitectura.dot -o arquitectura-sistema.pdf
```

**Para editar las vistas complementarias.** Los archivos `.mmd` se editan y exportan en [mermaid.live](https://mermaid.live), o desde línea de comandos con `@mermaid-js/mermaid-cli`:

```bash
mmdc -i archivo.mmd -o archivo.png
```

---

## Convención de colores

Los diagramas usan una codificación consistente por tipo de nodo, alineada con las categorías que exige el criterio de evaluación:

| Color | Tipo de nodo |
|---|---|
| Azul | Trigger (punto de entrada) |
| Naranja | Router (IF / SWITCH) |
| Morado | Nodo de IA (Cohere) |
| Verde | Destino de datos (Airtable, Supabase, Notion) |
| Gris | Nodo de proceso (API / CODE) |
| Amarillo | Espera / control de SLA |
| Rojo | Manejo de errores |

---

## Nota de vigencia

El diagrama refleja el estado del sistema al **17 de agosto de 2026**, con los ocho workflows publicados y el flujo crítico (WF-01 → WF-02 → WF-03 → WF-04/WF-07) validado de extremo a extremo con datos reales.

WhatsApp Business y Microsoft Teams aparecían en el diseño inicial del proyecto y fueron retirados del alcance. Los nodos correspondientes se eliminaron de WF-01 y WF-07, y los diagramas de esta carpeta documentan únicamente los canales efectivamente implementados: formulario web, Gmail y Slack.
