# Dashboard simple de forecasting en Streamlit

Proyecto sencillo para una clase introductoria. No usa subcarpetas: todos los archivos estan en la misma carpeta.

## Archivos

- `app.py`: dashboard en Streamlit.
- `generar_datos.py`: genera la base sintetica.
- `ventas_dashboard.csv`: datos de ventas.
- `requirements.txt`: librerias necesarias.

## Como ejecutar

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Como regenerar los datos

```bash
python generar_datos.py
```

## Datos

La base contiene 1,800 filas:

- 12 series de tiempo.
- 150 dias por serie.
- Tendencias crecientes y decrecientes.
- Estacionalidad semanal aditiva.
- Promociones cortas.
- Pequeno efecto de fin de mes.
- Ruido aleatorio.

## Modelo usado

En `app.py` se usa Holt-Winters con:

```python
trend="add"
seasonal="add"
seasonal_periods=7
```

Esto representa tendencia aditiva y estacionalidad semanal aditiva.
