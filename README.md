# Monitor económico semanal

Flujo automatizado que consulta el tipo de cambio FIX y la tasa objetivo en la API de Banco de México, calcula los cambios de la semana, redacta un resumen con IA, lo verifica y lo envía por correo. Un tablero de Power BI muestra el histórico.

![Tablero](capturas/tablero.png)

![Correo semanal](capturas/correo.png)

## El problema

Revisar indicadores a mano cada semana toma tiempo y se presta a errores al copiar cifras. El caso de ejemplo es el área de finanzas de una empresa que importa en dólares.

## Cómo funciona

```
API de Banxico → descargar.py → calcular.py → resumen_ia.py → enviar.py
                      │              │              │
                indicadores.csv  resumen.csv  resumen_ia.csv → Power BI
```

| Archivo | Qué hace |
|---|---|
| `descargar.py` | Descarga dos años de historial (series SF43718 y SF61745) |
| `calcular.py` | Compara el último dato con el de una semana antes |
| `resumen_ia.py` | Pide el texto a Gemini y verifica cifras y sentido del cambio |
| `enviar.py` | Envía el resumen por Gmail |
| `principal.py` | Ejecuta todo en orden, registra el resultado y avisa de errores |

## Decisiones de diseño

- **Python calcula, la IA solo redacta.** El modelo recibe las cifras ya calculadas.
- **Verificación antes de guardar.** Las cifras del texto deben coincidir con las calculadas y deben aparecer las palabras correctas de alza o baja. No evalúa todo el sentido del texto.
- **Respaldo sin IA.** Si el paso de IA falla, se envía un resumen armado con reglas.
- **Errores visibles.** Cada ejecución queda en `registro.log`; si un paso falla, se intenta avisar por correo.

## Tecnologías

Python (requests, pandas, python-dotenv, google-genai), API SIE de Banxico, API de Gemini, Power BI y DAX, Programador de tareas de Windows.

## Cómo ejecutarlo

1. Instala las dependencias:

   ```
   pip install -r requirements.txt
   ```

2. Crea un archivo `.env` a partir de `.env.example` con tus propias claves:
   - Token de Banxico: https://www.banxico.org.mx/SieAPIRest/service/v1/token
   - Clave de Gemini: Google AI Studio
   - Contraseña de aplicación de Gmail (requiere verificación en dos pasos)
3. Ejecuta `python principal.py`.
4. Para automatizarlo, crea una tarea semanal en el Programador de tareas que ejecute `principal.py` desde la carpeta del proyecto.

## Limitaciones

- La computadora debe estar encendida y con internet.
- Power BI se actualiza manualmente con el botón **Actualizar**; hay que ajustar la ruta de los CSV en otra computadora.
- El FIX solo se publica en días hábiles, por eso las fechas de ambos indicadores pueden diferir.

## Siguientes mejoras

- Agregar más indicadores, como la inflación.
- Ejecutar el flujo en la nube.
- Pruebas automáticas para los cálculos y la verificación.

Fuente de datos: Banco de México (SIE).