# Juntas de auditoría — procedimiento

Cómo se convoca, se corre y se aplica una junta. El cuándo y el para qué están en [`auditorias.md`](../docs/contrato/auditorias.md).
Los roles se materializan desde [`board-auditor.yaml`](./board-auditor.yaml) y
[`board-conciliator.yaml`](./board-conciliator.yaml): el mismo rol, con un lente distinto cada vez.

## Las dos juntas

| Junta | Lentes (un experto por cada uno) |
|---|---|
| **Backend** (cómo está hecho) | Lógica · Eficiencia · Seguridad y privacidad · Lo que entrega · **Claridad es Cariño** |
| **Frontend** (lo que recibe la persona) | Lógica de la interacción · Eficiencia · Estilo visual · Accesibilidad y primer uso · **Claridad es Cariño** |

Un lente que no aplica se omite, y el informe dice cuál y por qué. En la siguiente auditoría conviene cambiar alguno:
los ángulos nuevos encuentran lo que los de siempre no ven.

## Antes de convocar

1. Se fija **qué se audita** (commit o versión) y nadie lo cambia mientras dure.
2. Se reúnen las **restricciones**: las decisiones vigentes (ADR en `docs/decisions/`) y todo lo que ya se descartó. Van en cada encargo.
   También va el tema de `docs/estandar/` que le sirva a cada lente, para citar la regla (CB-NNN) y no una opinión.
3. Se reúnen los **pendientes** de la auditoría anterior, para decir cuáles se resolvieron.
4. Se te muestra el alcance, los lentes y cuántos agentes son. **Empieza con tu «procede».**

## Cómo se corre

| Paso | Qué pasa | Regla |
|---|---|---|
| 1. Independiente | Cada experto revisa solo y escribe su informe en un archivo | Agentes nuevos, sin leer a los demás |
| 2. Debate | Cada uno lee a su junta y confirma, corrige o retira | Se compara con el paso 1: ningún hallazgo se pierde sin decirlo. Si dos se unen, confirma quien lo recibe |
| 3. Verdad | El primer conciliador comprueba cada hallazgo contra el código o los datos, y reproduce los tres más graves | Marca: confirmado, cierto en parte o refutado |
| 4. Valor | El segundo ordena por lo que siente quien usa el producto | Primero lo que hoy es falso; los controles nuevos, al final |
| 5. Doctrina | El tercero revisa contra los dos principios y tus decisiones, y escribe la síntesis | Conserva las citas a decisiones |

**Reglas que evitan los errores conocidos**

- **Que varios coincidan confirma el hecho, no su gravedad.** La gravedad solo sube con una comprobación nueva.
- Quien recomienda algo contrario a una decisión vigente la cita y trae evidencia nueva.
- Cada hallazgo trae dónde está, cómo reproducirlo y qué le pasa a la persona. Sin eso es una opinión, y se dice.
- Los informes no citan datos privados: ni nombres, ni rutas, ni documentos. Se revisan antes de guardarlos.
- Si un agente falla por la red, se relanza. Si no se pudo, el informe dice qué lente faltó.

## El informe

`docs/audit/AAAA-MM-DD-junta.md`, que se lea de una sentada (unos 25 grupos de hallazgos como máximo):

1. **En una frase:** cómo está el producto y qué hacer primero.
2. **Qué mejoró** desde la anterior, y qué quedó a medias.
3. **Qué todavía no es cierto:** lo que el producto dice o aparenta y no cumple.
4. **Las recomendaciones, máximo diez,** en orden. Cada una se puede aceptar por separado.
5. **Lo que te toca decidir,** con las opciones y la recomendada.
6. **Desacuerdos y pendientes,** con su prueba propuesta. Nada se pierde por no estar entre las diez.

## Aplicarlo

- Eliges qué se aplica. Cada recomendación aceptada es una etapa y lleva una prueba con su **caso difícil**.
- Si un hallazgo salió de un documento privado, primero se crea un equivalente sintético para la prueba.
- Al final se marca cada una: **resuelta, en parte o pendiente**. Lo parcial se dice parcial.
- Lo que se rechaza se anota en las decisiones: «no hacemos X, porque…».
- **Junta de dudas:** si al aplicar surge una pregunta sobre *personas* (qué entenderían, qué preferirían) que ninguna
  decisión cubre, tres a cinco agentes la deliberan y dejan su recomendación y su disenso. Las dudas de código se
  miden, no se deliberan. Decides tú.

## Cuándo parar

Los hallazgos bajan de gravedad en cada ronda. Cuando ya solo aparecen bordes de lo nuevo, se para. **Máximo cinco
auditorías por versión mayor;** los pendientes pasan a la siguiente.
