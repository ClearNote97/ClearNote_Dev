# Flujos de datos

Con esta página suele bastar. Abre una regla solo si se cumple su «ábrela si».

| Regla | Ábrela si… |
|---|---|
| **[CB-014](../reglas/CB-014.md)** Correr dos veces la misma carga deja lo mismo: reemplaza el periodo o reconoce lo que ya entró por su llave. | una carga escribe sobre algo que ya tiene datos |
| **[CB-015](../reglas/CB-015.md)** Si una validación falla, detén la carga. Aparta o marca filas solo si alguien lo decidió; cuéntalas y guarda el motivo. | llegan filas malas y hay que decidir si se sigue |
| **[CB-016](../reglas/CB-016.md)** Guarda cuándo pasó y cuándo llegó; agrupa por cuándo pasó. Decide antes qué se hace con lo que llega tarde. | hay datos atrasados o meses ya cerrados |
| **[CB-017](../reglas/CB-017.md)** Todo entregable dice su insumo, fecha de corte, momento de la corrida y versión del código. | vas a publicar un resultado o alguien pregunta de dónde sale una cifra |
