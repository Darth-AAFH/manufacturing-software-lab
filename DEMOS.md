# Catálogo de demos ejecutables

Instala Python 3.10 o posterior, ejecuta `python -m pip install -r requirements.txt` desde la raíz y elige una demo. `python portfolio.py all` recorre las 22. Los archivos de cada ejecución se guardan en una carpeta nueva bajo `demo-output`. Puedes elegir otra carpeta con `--out`. Las imágenes, las identidades y los datos se generan localmente.

ControlSoftware tiene [su propio repositorio con la integración Java, FastAPI y SQLite](https://github.com/Darth-AAFH/controlsoftware-demo).

## programs

**Control de programas.** Compara la revisión más reciente con los componentes requeridos y devuelve las referencias sin cobertura.

```shell
python portfolio.py programs
```

## transfer

**Transferencia de resultados de inspección.** Archiva un lote XML por su contenido y reconoce su reenvío como duplicado.

```shell
python portfolio.py transfer
```

## ict

**Recolector de pruebas en circuito.** Lee resultados de dos tarjetas, cuenta mediciones y detecta un valor fuera de tolerancia.

```shell
python portfolio.py ict
```

## visorone

**VisorOne.** Genera una imagen distinta para cada intento y cara de una tarjeta.

```shell
python portfolio.py visorone
```

## cad

**Mapas CAD.** Proyecta los componentes de la cara elegida sobre un mapa SVG.

```shell
python portfolio.py cad --side BOTTOM
```

## finding

**Administrador de tarjetas.** Busca la observación por serie, intento, cara y componente. Un intento inexistente devuelve `found: false`.

```shell
python portfolio.py finding --serial DEMO-BOARD-01 --attempt 2 --side TOP --component R7
```

## depth

**Visor de inspección 2D y 3D.** Toma una sección de una matriz de alturas y guarda la vista de profundidad.

```shell
python portfolio.py depth
```

## capture

**Captura de evidencia en estación.** Guarda una captura sintética en una cola local y verifica su contenido antes de retirar el pendiente.

```shell
python portfolio.py capture
```

## mosaic

**Reconstrucción de imágenes de rayos X.** Arma un mosaico a partir de dos fragmentos desordenados y compara los píxeles con la referencia.

```shell
python portfolio.py mosaic
```

## metrics

**Métricos.** Calcula tarjetas únicas, pasadas, falsas llamadas y defectos confirmados desde SQLite.

```shell
python portfolio.py metrics
```

## chip

**Chip.** Consulta tickets o falsos en SQLite y guarda un vínculo al registro de respaldo. Este ejemplo reconoce un conjunto acotado de preguntas y funciona sin un servicio de IA.

```shell
python portfolio.py chip --question "cuántos falsos"
```

## gate

**Validación de prueba funcional.** Evalúa el intento más reciente de cada unidad para decidir si puede avanzar.

```shell
python portfolio.py gate
```

## tickets

**TicketsWeb.** Sigue el mismo folio desde la asignación hasta la transferencia y el cierre.

```shell
python portfolio.py tickets
```

## attendance

**Asistencia por turno.** Une una entrada y una salida que cruzan medianoche y detecta una marca duplicada.

```shell
python portfolio.py attendance
```

## xray

**Visor de hallazgos de rayos X.** Recorta la región solicitada de una imagen de inspección de ejemplo.

```shell
python portfolio.py xray --component C3
```

## report

**Reportes de inspección por serie.** Exporta un reporte HTML por serie con las imágenes de sus pasadas.

```shell
python portfolio.py report
```

## solder

**Mediciones de soldadura.** Normaliza dos variantes de XML y exporta a CSV el porcentaje por unión.

```shell
python portfolio.py solder
```

## matrix

**Lectura de códigos Data Matrix.** Codifica una serie ficticia como Data Matrix PNG y la vuelve a leer desde el archivo.

```shell
python portfolio.py matrix --serial DEMO-BOARD-22
```

## wip

**Reporte de trabajo en proceso.** Cuenta tarjetas distintas por día y operación exacta y exporta los totales a CSV.

```shell
python portfolio.py wip
```

## juno

**JUNO AI.** Ilustra la consulta de procedimientos y su canalización por área con dos procedimientos inventados. Recreación local del concepto de equipo.

```shell
python portfolio.py juno --question "pedir material"
```

## panel

**Trazabilidad por tarjeta hija.** Lee un panel con dos revisiones y conserva el historial de cada tarjeta hija.

```shell
python portfolio.py panel
```

## segment

**Evaluación de segmentación.** Compara dos máscaras sobre una imagen sintética y calcula la intersección sobre la unión.

```shell
python portfolio.py segment
```
