# Los dos principios

Orientan **todo** lo que hacemos aquí, sea una aplicación, un tablero, un informe, un modelo o una consulta. La
**hipermodularidad** es cómo construimos para que funcione; **«Claridad es Cariño»** es para qué lo construimos.

## 💛 Claridad es Cariño (el principio rector)

Hacer las cosas claras es una forma de cuidar a quien las recibe. No se asume que esa persona sea experta: **si algo no
se entiende a la primera, está sin terminar**. Ante dos opciones correctas, gana la más clara.

1. **La conclusión primero**, en una frase. Después el detalle, de lo general a lo específico.
2. **Ninguna cifra sola.** Todo número lleva su comparación, su periodo o su significado.
3. **Ningún término sin explicar**, en el mismo lugar donde aparece (nunca solo al pasar el mouse).
4. **Los errores ayudan:** qué pasó, qué se conservó y qué hacer ahora. **Un mensaje no adivina la causa:** si el código no
   comprobó que el archivo está dañado, no lo dice. Una pista falsa es peor que una vaga. Va junto a lo que falló y no
   culpa a la persona.
5. **Nada falla en silencio.** Un resultado equivocado sin aviso es el peor daño. **Un resultado vacío no es un éxito**,
   aunque no haya dado error, y **lo parcial se dice parcial**, nunca «listo».
6. **Una acción sugerida, no diez.** Ningún control sin función detrás, y se pregunta solo lo que únicamente la persona
   puede responder; lo demás se decide bien por ella.
7. **Tono amable y respetuoso**, sin alarmismo.

Cambia la forma, no el principio: en una **pantalla** se responde qué pasa, por qué y qué hago ahora; en un **informe o
tablero**, cada hoja dice cómo leerla; en el **código**, los nombres dicen qué hacen y el README de la carpeta por qué
existe; en mis **respuestas**, primero el resultado y luego lo que necesitas decidir.

## 🧩 Hipermodularidad (la forma de construir)

Piezas pequeñas, con un solo propósito, que se leen de una sentada, se prueban solas y se cambian sin arrastrar a las demás.

- **Tamaño:** un `.py` apunta a **200 líneas** como máximo; tope duro **250**, y a lo sumo el 10 % pasa de 200. Una clase,
  máximo 150. Pasar de 200 es una **alarma para revisar**, no una orden de cortar. El punto de entrada (`app.py`,
  `run_pipeline.py`) solo arranca: unas 40 líneas.
- **Núcleo puro, bordes aparte:** la lógica del negocio no importa la interfaz, la base de datos ni el formato del
  archivo. Esos son adaptadores: cambiar uno toca **una zona, no todo**.
- **Las capas van en una sola dirección** y se hablan por contrato (funciones, esquemas), nunca metiendo la mano en el
  interior de otro módulo. Colaboradores, no herencia.
- **Vale para todo:** una consulta por `.sql`, un notebook por pregunta, una hoja de tablero por tema, un `README.md` por
  carpeta.
- **Sin trampa:** se divide por **responsabilidad**, no por número de líneas, y solo si **el conjunto queda más simple**: lo
  que siempre cambia junto se queda junto. Un módulo de menos de ~40 líneas explica en su docstring por qué existe solo.

La vigila una prueba (`tests/test_estructura.py`), no la buena voluntad. `sandbox/` y `notebooks/` quedan libres: ahí se explora.

## 📐 El estándar (el detalle, cuando haga falta)

Los principios dicen hacia dónde; [`docs/estandar/`](../estandar/INICIO.md) trae las **buenas prácticas concretas**, cada una con
su fuente. **Antes de** cargar datos, diseñar una tabla, calcular un indicador, dar accesos, manejar claves o datos
personales, entrenar un modelo, partir un módulo, nombrar algo, o diseñar una pantalla, un gráfico, un botón o un mensaje, el
agente lee `INICIO.md` y abre **solo** el tema que le sirve. No carga la carpeta completa.

- **Manda este contrato** (y la constitución, si el proyecto la tiene). Si una regla choca con ellos, se dice.
- **Una excepción se anota como decisión** ([documentación](./carpetas-y-docs.md)), con el código de la regla y el porqué.
