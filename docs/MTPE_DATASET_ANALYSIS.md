# Análisis del dataset del MTPE

Archivo: `data/Dataset__Noti_AT_Mort_SAT_0.csv` (no se modifica).

- Filas: **2172**
- Columnas: **9**
- Codificación: ISO-8859-1 · separador `|` · las dos primeras líneas son títulos (se descartan con `skiprows=2`).
- Fuente: MTPE – SAT, Notificaciones de Accidentes de Trabajo Mortales (2012–2024), corte 2024-07-18.
- Periodo: 2012–2024
- Filas duplicadas exactas: **191** (se conservan, ver limitaciones).

## Columnas originales

| Columna | Tipo (leído) | Nulos/vacíos | Valores únicos |
|---|---|---|---|
| FECHA_CORTE | texto | 0 | 1 |
| ANIOS | texto | 0 | 13 |
| MES | texto | 0 | 24 |
| ACTIVIDAD_ECONÓMICA | texto | 0 | 23 |
| REGIÓN | texto | 0 | 27 |
| SEXO | texto | 0 | 4 |
| V_DESCATOCU | texto | 45 | 14 |
| V_DESFORMA | texto | 0 | 35 |
| V_DESAGENTE | texto | 0 | 46 |

## Valores y normalización

### ACTIVIDAD_ECONÓMICA

Valores originales: 23 → normalizados: 16

| Valor normalizado | Notificaciones |
|---|---|
| Explotación de minas y canteras | 425 |
| Industrias manufactureras | 296 |
| Actividades inmobiliarias, empresariales y de alquiler | 281 |
| Construcción | 281 |
| Transporte, almacenamiento y comunicaciones | 272 |
| Comercio al por mayor y al por menor | 151 |
| Administración pública y defensa | 104 |
| Agricultura, ganadería, caza y silvicultura | 103 |
| Suministro de electricidad, gas y agua | 89 |
| Otras actividades de servicios comunitarios, sociales y personales | 66 |
| Intermediación financiera | 33 |
| Servicios sociales y de salud | 27 |
| Pesca | 16 |
| Enseñanza | 14 |
| Hoteles y restaurantes | 13 |
| No determinado | 1 |

### REGIÓN

Valores originales: 27 → normalizados: 25

| Valor normalizado | Notificaciones |
|---|---|
| Lima | 1165 |
| Arequipa | 148 |
| La Libertad | 138 |
| Callao | 101 |
| Piura | 97 |
| Junín | 63 |
| Lambayeque | 50 |
| Cusco | 50 |
| Áncash | 49 |
| Cajamarca | 39 |
| Ica | 33 |
| Ayacucho | 29 |
| Loreto | 26 |
| Puno | 24 |
| Pasco | 23 |
| Huánuco | 22 |
| San Martín | 21 |
| Moquegua | 16 |
| Tacna | 16 |
| Huancavelica | 16 |
| Ucayali | 16 |
| Apurímac | 9 |
| Amazonas | 8 |
| Tumbes | 7 |
| Madre de Dios | 6 |

### SEXO

Valores originales: 4 → normalizados: 2

| Valor normalizado | Notificaciones |
|---|---|
| Hombre | 2046 |
| Mujer | 126 |

### V_DESCATOCU

Valores originales: 14 → normalizados: 13

| Valor normalizado | Notificaciones |
|---|---|
| Empleado | 590 |
| Operario | 532 |
| Obrero | 490 |
| Otros | 260 |
| Peón | 131 |
| Oficial | 51 |
| No determinado | 45 |
| Técnico | 27 |
| Capataz | 25 |
| Funcionario | 9 |
| Trabajador independiente | 7 |
| Jefe de planta | 3 |
| Agricultor | 2 |

### V_DESFORMA

Valores originales: 35 → normalizados: 35

| Valor normalizado | Notificaciones |
|---|---|
| OTRAS FORMAS | 520 |
| CAIDA DE PERSONAL DE ALTURA | 246 |
| CHOQUE DE VEHICULOS | 176 |
| APRISIONAMIENTO O ATRAPAMIENTO | 171 |
| OTRAS FORMAS DE ACCIDENTE NO CLASIFICADAS POR FALTA DE DATOS SUFICIENTES | 135 |
| ATROPELLAMIENTO POR VEHICULOS | 108 |
| DERRUMBES O DESPLOMES DE INSTALACIONES | 99 |
| CONTACTO CON ELECTRICIDAD | 99 |
| GOLPES POR OBJETOS EXCEPTO CAIDAS | 81 |
| CAIDA DE OBJETOS | 80 |
| CAIDAS DE PERSONAS | 55 |
| CHOQUE CONTRA OBJETO | 48 |
| CAIDA DE PERSONAS AL AGUA | 40 |
| PISADAS SOBRE CHOQUES CONTRA O GOLPES POR OBJETOS A EXCEPCION DE CAIDAS DE OBJETOS | 40 |
| CAIDAS DE OBJETOS | 36 |
| EXPLOSION O IMPLOSION | 34 |
| CAIDA DE PERSONAS A NIVEL | 32 |
| EXPOSICION A O CONTACTO CON SUSTANCIAS NOCIVAS O RADIACIONES | 32 |
| ATRAPADA POR UN OBJETO O ENTRE OBJETOS | 28 |
| AGRESION CON ARMAS | 21 |
| ESFUERZOS FISICOS O FALSOS MOVIMIENTOS | 17 |
| CONTACTO CON LA CORRIENTE ELECTRICA | 16 |
| EXPOSICION A PRODUCTOS QUIMICOS | 10 |
| PUNZO CORTANTES | 7 |
| INCENDIO | 6 |
| PISADAS SOBRE OBJETO | 6 |
| CONTACTO CON PRODUCTOS QUIMICOS | 5 |
| CONTACTO CON MATERIAS CALIENTES O INCANDESCENTES | 5 |
| EXPOSICION A O CONTACTO CON TEMPERATURAS EXTREMAS | 5 |
| CONTACTO CON FUEGO | 4 |
| EXPOSICION AL CALOR | 3 |
| CONTACTO CON CALOR | 3 |
| ESFUERZOS EXCESIVOS O FALSOS MOVIMIENTOS | 2 |
| EXPOSICION A RADIACIONES IONIZANTES | 1 |
| MORDEDURA DE ANIMALES | 1 |

### V_DESAGENTE

Valores originales: 46 → normalizados: 46

| Valor normalizado | Notificaciones |
|---|---|
| OTROS | 659 |
| VEHICULOS O MEDIOS DE TRANSPORTE EN GENERAL | 483 |
| MAQUINAS Y EQUIPOS EN GENERAL | 150 |
| AGENTES NO CLASIFICADOS POR FALTA DE DATOS SUFICIENTES | 113 |
| ELECTRICIDAD | 79 |
| MEDIOS DE TRANSPORTE Y DE MANUTENCION | 72 |
| AMBIENTE DEL TRABAJO | 62 |
| TECHO | 50 |
| HERRAMIENTAS PORTATILES MANUALES MECANICOS ELECTRICAS NEUMATICAS ETC | 42 |
| APARATOS PARA IZAR O MEDIOS DE ELEVACION | 41 |
| MATERIALES SUSTANCIAS Y RADIACIONES | 39 |
| PISO | 38 |
| OTROS APARATOS | 38 |
| FACTORES CLIMATICOS | 37 |
| ESCALERA | 36 |
| MAQUINAS | 31 |
| ARMA DE FUEGO | 24 |
| CABLEADO DE ELECTRICIDAD | 22 |
| MATERIAS PRIMAS | 19 |
| ONDA EXPANSIVA | 15 |
| ANDAMIOS | 14 |
| ABERTURAS PUERTAS PORTONES PERSIANAS | 14 |
| PAREDES | 12 |
| SUSTANCIAS QUIMICAS PLAGUICIDAS | 8 |
| PARALELAS | 7 |
| ESTANTERIAS | 6 |
| LINEAS DE GAS | 6 |
| LINEAS DE AIRE | 6 |
| ARMA BLANCA | 6 |
| ANIMALES | 5 |
| LINEAS O CANERIAS DE DESAGUES | 5 |
| REJILLAS | 3 |
| PRODUCTOS ELABORADOS | 3 |
| LINEAS O CANERIAS DE MATERIAS PRIMAS O PRODUCTOS | 3 |
| RECIPIENTES | 3 |
| PASARELAS | 3 |
| TUBOS DE VENTILACION | 3 |
| BANCOS DE TRABAJO | 3 |
| VENTANAS | 2 |
| MUEBLES EN GENERAL | 2 |
| RAMPAS | 2 |
| VEGETALES | 2 |
| ASIENTOS EN GENERAL | 1 |
| LINEAS O CANERIAS DE AGUA | 1 |
| ARCHIVOS | 1 |
| OTROS AGENTES NO CLASIFICADOS BAJO OTRAS DENOMINACIONES | 1 |

## Distribución por año

| Año | Notificaciones |
|---|---|
| 2012 | 189 |
| 2013 | 177 |
| 2014 | 128 |
| 2015 | 179 |
| 2016 | 151 |
| 2017 | 161 |
| 2018 | 152 |
| 2019 | 233 |
| 2020 | 162 |
| 2021 | 214 |
| 2022 | 70 |
| 2023 | 249 |
| 2024 | 107 |

## Principales agentes del accidente

| Agente | Notificaciones |
|---|---|
| OTROS | 659 |
| VEHICULOS O MEDIOS DE TRANSPORTE EN GENERAL | 483 |
| MAQUINAS Y EQUIPOS EN GENERAL | 150 |
| AGENTES NO CLASIFICADOS POR FALTA DE DATOS SUFICIENTES | 113 |
| ELECTRICIDAD | 79 |
| MEDIOS DE TRANSPORTE Y DE MANUTENCION | 72 |
| AMBIENTE DEL TRABAJO | 62 |
| TECHO | 50 |
| HERRAMIENTAS PORTATILES MANUALES MECANICOS ELECTRICAS NEUMATICAS ETC | 42 |
| APARATOS PARA IZAR O MEDIOS DE ELEVACION | 41 |

## Qué se puede y qué no se puede afirmar

**Se puede afirmar**

- Número de notificaciones de accidentes mortales por actividad, región, forma y agente.
- Comparaciones relativas entre esas categorías dentro del periodo 2012–2024.

**No se puede afirmar**

- Total de accidentes (solo hay mortales).
- Número de trabajadores fallecidos: cada fila es una notificación y no hay identificador de evento ni de persona.
- Fecha exacta, hora, edad, antigüedad ni gravedad: no existen esas columnas.
- Probabilidad de que ocurra un accidente en un establecimiento concreto.

Los duplicados se conservan porque dos notificaciones idénticas pueden corresponder a dos víctimas del mismo evento; deduplicar sin identificador de evento alteraría los conteos.
