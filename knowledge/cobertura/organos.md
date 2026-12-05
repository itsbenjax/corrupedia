# Inventario institucional

Corte del 5 de diciembre de 2026. El [directorio general](organismos-cplt.csv) conserva las 1.304 claves de organismo publicadas por el CPLT, la denominación literal y los indicadores de enlace de SAI y TA. Incluye fichas históricas, de prueba y unidades territoriales. Para afirmar que un órgano existía en una fecha o tenía una atribución hace falta su acto orgánico y su período. [Directorio oficial](https://www.consejotransparencia.cl/transparencia_activa/datoabierto/archivos/lista_enlaces_banner_sai.html)

| Universo observado | Inventario | Evidencia de contenido y límites |
| --- | --- | --- |
| Municipalidades | 345 códigos MU conciliados con 345 entidades y 346 comunas | El proceso 111 identifica una fiscalización por entidad. La matriz municipal desglosa las fuentes por materia. [Correspondencias](../dominios/transparencia/2026-12-05/directorio.csv) · [Cobertura por región](resumen.md) |
| Ejecutivo | 25 encabezados ministeriales y 398 fichas del filtro CPLT | Hay tres renglones de Presidencia por corte SIAP, diciembre de 2025 y octubre de 2026. Los 398 registros incluyen servicios, subsecretarías, hospitales y otras unidades. El directorio Gob.cl declara 162 servicios con rótulos históricos. Está pendiente reconciliar su vigencia y dependencia órgano por órgano. [Ministerios y límites](../dominios/ejecutivo/evidencia.md) |
| GORE y CORE | 16 GORE con CUT regional, clave CPLT y grupo DIPRES 2026. Referencias para 16 CORE, con contenido revisado en 13 | DIPRES permitió cotejar los 16 rótulos territoriales de inversión y conservar tres filas de ejemplo. Hay muestras de actas y antecedentes de fiscalización. La matriz distingue la publicación de acuerdos y actos de la ejecución y del desembolso. [Matriz de los GORE](../dominios/gore/cobertura-regional.csv) |
| Congreso, elecciones y autoridades | Ambas cámaras, BCN, Servel, TER y Tricel. Poderes y mandatos por período | El boletín 11179-13 tiene trámite, votación, asistencia y publicación comprobados. El acta de alcaldía de Providencia y la instalación permiten contrastar cargo y período. La nómina actual de titulares y la historia de afiliaciones siguen abiertas. [Congreso](../dominios/congreso/evidencia.md) · [Elecciones](../dominios/elecciones/evidencia.md) |
| Control y justicia | 46 fichas del filtro CPLT de control, justicia y empresas. 17 jurisdicciones de cortes de apelaciones | Hay informe CGR 595/2024 con institución y período auditado. El seguimiento, el estado firme y la cobertura del conjunto de auditorías se deben acreditar por expediente. Las estadísticas no se atribuyen a personas. [Control y justicia](../dominios/fiscalizacion/evidencia.md) |
| Empresas públicas | 28 fichas en el directorio de Hacienda | La unidad es la ficha de empresa de esa edición. Faltan los perímetros societarios y el respaldo por ejercicio para incluir filiales o consolidar cuentas. [Directorio de Hacienda](../dominios/fiscalizacion/empresas-hacienda.csv) |
| Transferencias y convenios | Fichas, convenios, resoluciones e informes de órganos otorgantes y receptores | En Ancud, el folio 3374384 y el convenio difieren en la cronología del acto. En Lago Verde se comprobó el techo del convenio y la autorización anual. La cuota efectivamente pagada y la rendición aprobada requieren documentos distintos. [Evidencia por expediente](../dominios/transferencias/evidencia.md) |

Las selecciones municipal, Ejecutivo, GORE y control/justicia/empresas identifican en conjunto **804 claves distintas** del directorio de 1.304. Una clave figura en dos selecciones. Las otras **500** también están individualizadas en el CSV general. Se distribuyen por prefijo publicado en CM (251), MA (74), AB (56), FU (40), PP (26), UN (18), CF (15), FM (7), CO (6), NR (5), CT (1) y CU (1). Para esas fichas se conoce el rótulo de directorio. Faltan correspondencias orgánicas vigentes y muestras de sus actos y períodos. Universos como empresas estatales de Hacienda o jurisdicciones de apelación tienen sus propias claves. Sus cantidades no se agregan a las 1.304.

Para repetir la proyección, use una copia del HTML del CPLT con SHA-256 `536de6fa369baeb7acb8db2856872420bfb87cb2283da31b97c19063940f2721`. La salida del corte tiene SHA-256 `3aa601c7ceb9cde24083898370893a245d93ab4886f7a2b3bc6236c592b87e7b`. El selector lee el archivo local en su codificación de origen.

```sh
python3 -B knowledge/dominios/ejecutivo/proyectar.py cplt-todos < directorio-cplt.html > /tmp/organismos-cplt.csv
cmp /tmp/organismos-cplt.csv knowledge/cobertura/organismos-cplt.csv
```

Los pendientes de vigencia, períodos, gasto y documentación tienen entregables y responsables propuestos por perfil en el [backlog](../linear/backlog.md).
