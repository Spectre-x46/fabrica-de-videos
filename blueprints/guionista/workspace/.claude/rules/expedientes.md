---
description: Formatos congelados del expediente de un episodio frente al guionista
paths:
  - "fabrica/episodios/**"
---

# Expedientes de episodio

- Formatos congelados: `guion.md`, `guion-lectura.md`, `locucion/guion-locucion.md` y `episodio.json`
  (indentación de un espacio, caracteres no ASCII sin escapar, orden de claves intacto).
- `fuentes.md` es de solo lectura para el guionista: la investigación la hace la skill `episodio`.
- El guionista escribe solo en `historia/vN/`. Pasar una versión al expediente es `adoptar`, que
  respalda los archivos anteriores como `<nombre>.anterior-AAAA-MM-DD.md`.
- El motor nunca deja un estado más allá de `guion_en_revision`: la escucha de Felipe decide el resto.
- Los audios y renders siguen fuera de Git (ver `.gitignore`).
