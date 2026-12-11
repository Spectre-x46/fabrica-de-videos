---
description: Convenciones de las pruebas del guionista
paths:
  - "fabrica/guionista/tests/**"
---

# Pruebas del guionista

- Ninguna prueba usa la red ni el Claude Code real: backend `falso`, un `claude` falso escrito en
  `tmp_path` y `httpx.MockTransport` para `openai-compatible`.
- Nunca se escribe en `tests/fixtures/` ni en `fabrica/episodios/`: se copia a `tmp_path` (fixture
  `episodio_prueba` de `conftest.py`).
- El ep. 001 real (`fabrica/episodios/001-arqueologos-del-futuro`) se lee y nunca se modifica. El
  ep. 002 no está en Git: ninguna prueba puede exigirlo; si una prueba lo usa, lo hace solo cuando
  existe y sin `pytest.skip`.
- Las respuestas falsas viven en `tests/fixtures/respuestas/<etapa>.json`: un arreglo JSON; la llamada
  k de esa etapa recibe el elemento min(k, n − 1). Una prueba que necesita otras respuestas crea su
  propio directorio en `tmp_path` y apunta `backends.falso.dir` ahí (con `dataclasses.replace`).
- La caché de las pruebas va a `tmp_path`; el backend `falso` nunca usa caché.
- Sin `pytest.skip`, `xfail` ni `-k` para esquivar una prueba roja.
- Ayudas compartidas como fixtures en `conftest.py`: el modo `--import-mode=importlib` impide que los
  módulos de prueba se importen entre sí.
