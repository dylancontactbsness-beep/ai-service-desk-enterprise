# Diagramas

Diagramas fuente en formato Mermaid (`.mmd`), consistentes con la sección 4 y 7 de `Documentacion/DOCUMENTACION_TECNICA.md`.

| Archivo | Contenido |
|---|---|
| `arquitectura-general.mmd` | Vista completa: canales, orquestación, capa IA y datos |
| `flujo-principal-secuencia.mmd` | Secuencia end-to-end de un ticket, caso automático vs. HITL |
| `ciclo-aprobacion-hitl.mmd` | Estados del ciclo de aprobación humana |

## Cómo visualizarlos

- **GitHub:** se renderizan automáticamente si se incrustan dentro de un bloque ```` ```mermaid ```` en cualquier `.md` del repositorio (ya se hace en el `README.md` principal).
- **Edición / exportación a PNG o SVG:** [mermaid.live](https://mermaid.live) — pegar el contenido del `.mmd` y exportar como imagen para incluir en `Arquitectura.pdf`.
- **Línea de comandos (opcional):** `@mermaid-js/mermaid-cli` (`mmdc -i archivo.mmd -o archivo.png`).

Las versiones exportadas como imagen (`.png`) para el PDF de arquitectura se agregarán en la tarea de generación de `Arquitectura.pdf`.
