---
name: construir-productor
description: Construir o reanudar el blueprint audiovisual local con gates offline y preservación brownfield.
---

## Cuándo usar
Al implementar tareas de blueprints/fabrica-audiovisual/tasks.json.

## Pasos
1. Leer reglas raíz y epic de la primera tarea ready en orden del array.
2. Marcar in_progress inmediatamente, preservar cambios ajenos y registrar hashes previos de rutas propias.
3. Implementar exclusivamente archivos declarados. Ejecutar todos los Verify y gates previos.
4. Inspeccionar índice, agregar rutas explícitas, commit por tarea y tag literal; marcar done.
5. Si falla, mantener pendiente/in_progress y reportar; no debilitar test ni aprobar producción.

## Verificar
Cada verify del task; en paso18 aceptar.py --sin-checkpoints y después del checkpoint --final.

## No hacer
No git add -A ni git add . ni reset --hard. No red ni créditos en gates; no autoaprobar escucha.
