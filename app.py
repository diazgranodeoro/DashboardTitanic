#---------------DASHBOARD CON DATOS DEL TITANIC CREADO CON STREAMLIT---------------#
#---------------CARGA DE LIBRERIAS---------------#
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

#---------------CONFIGURACION DE LA PAGINA---------------#
st.set_page_config(
    page_title="TITANIC EDA",
    layout="wide",
    page_icon="🚢"
)

#---------------DATA LOAD FUNCTION---------------#
@st.cache_data
def load_data(file_path=None, upload_file=None):
    """Carga datos desde un archivo CSV o un archivo subido, con caché."""
    try:
        if upload_file is not None:
            df = pd.read_csv(upload_file)
            st.success("Archivo subido correctamente.")
            # Normalizar nombres de columnas a minúsculas
            df.columns = [col.lower() for col in df.columns]
            return df
        elif file_path is not None:
            df = pd.read_csv(file_path)
            st.success("Datos cargados correctamente desde la ruta.")
            # Normalizar nombres de columnas a minúsculas
            df.columns = [col.lower() for col in df.columns]
            return df
        else:
            st.warning("Por favor, proporciona una ruta válida o sube un archivo.")
            return None
    except Exception as e:
        st.error(f"Error al cargar los datos: {e}")
        return None

def create_filters(df):
    """Crea filtros interactivos en la barra lateral."""
    st.sidebar.header("Filtros")

    filters = {}

    if 'sex' in df.columns:
        sex_options = ['All'] + sorted(df['sex'].unique().tolist())
        filters['sex'] = st.sidebar.selectbox("Sexo", sex_options)
    if 'pclass' in df.columns:
        pclass_options = ['All'] + sorted(df['pclass'].unique().tolist())
        filters['pclass'] = st.sidebar.selectbox("Clase", pclass_options)
    if 'embarked' in df.columns:
        embarked_options = ['All'] + sorted(df['embarked'].dropna().unique().tolist())
        filters['embarked'] = st.sidebar.selectbox("Puerto de Embarque", embarked_options)
    #survival filter
    if 'survived' in df.columns:
        survival_options = st.sidebar.multiselect(
            "Supervivencia",
            options=[0, 1],
            default=[0, 1],
            format_func=lambda x: "No Sobrevivió" if x == 0 else "Sobrevivió"
        ) 
        filters['survived'] = survival_options
    #Age filter
    if 'age' in df.columns:
        age_min, age_max = float(df['age'].min()), float(df['age'].max())
        filters['age range'] = st.sidebar.slider(
            "Rango de Edad",
            min_value=age_min,
            max_value=age_max,
            value=(age_min, age_max),
            step=1.0
        )
    #Fare filter
    if 'fare' in df.columns:
        fare_min, fare_max = float(df['fare'].min()), float(df['fare'].max())
        filters['fare range'] = st.sidebar.slider(
            "Rango de Tarifa",
            min_value=fare_min,
            max_value=fare_max,
            value=(fare_min, fare_max),
            step=1.0
        )
    
    return filters

def apply_filters(df, filters):
    """Aplica los filtros al DataFrame."""
    filtered_df = df.copy()
    
    if filters.get('sex') != 'All' and 'sex' in df.columns:
        filtered_df = filtered_df[filtered_df['sex'] == filters['sex']]
    if filters.get('pclass') != 'All' and 'pclass' in df.columns:
        filtered_df = filtered_df[filtered_df['pclass'] == filters['pclass']]
    if filters.get('embarked') != 'All' and 'embarked' in df.columns:
        filtered_df = filtered_df[filtered_df['embarked'] == filters['embarked']]
    if 'survived' in filters and filters['survived'] and 'survived' in df.columns:  # Check if not empty
        filtered_df = filtered_df[filtered_df['survived'].isin(filters['survived'])]
    if 'age range' in filters and 'age' in df.columns:
        age_min, age_max = filters['age range']
        filtered_df = filtered_df[(filtered_df['age'] >= age_min) & (filtered_df['age'] <= age_max)]
    if 'fare range' in filters and 'fare' in df.columns:
        fare_min, fare_max = filters['fare range']
        filtered_df = filtered_df[(filtered_df['fare'] >= fare_min) & (filtered_df['fare'] <= fare_max)]
    
    return filtered_df

def create_eda_plots(df):
    """Crea gráficos de análisis exploratorio de datos."""
    plots = {}

    try:
        # distribución de edades
        if 'age' in df.columns:
            fig_age = px.histogram(df, x='age', nbins=30, title='Distribución de Edades', 
                                  labels={'age': 'Edad', 'count': 'Cantidad'})
            fig_age.update_layout(showlegend=False)
            plots['age_distribution'] = fig_age
    except Exception as e:
        st.error(f"Error al crear el gráfico de distribución de edades: {e}")
    
    try:
        # supervivencia por sexo
        if 'sex' in df.columns and 'survived' in df.columns:
            sex_survival = df.groupby(['sex', 'survived']).size().reset_index(name='count')
            plots['sex_survival'] = px.bar(
                sex_survival, 
                x='sex', 
                y='count', 
                color='survived',
                title='Supervivencia por Sexo', 
                labels={'sex': 'Sexo', 'count': 'Cantidad', 'survived': 'Supervivencia'},
                color_discrete_map={0: 'red', 1: 'green'})
            plots['sex_survival'].update_layout(barmode='group')
    except Exception as e:
        st.error(f"Error al crear el gráfico de supervivencia por sexo: {e}")   

    try:
        # supervivencia por clase
        if 'pclass' in df.columns and 'survived' in df.columns:
            pclass_survival = df.groupby(['pclass', 'survived']).size().reset_index(name='count')
            plots['pclass_survival'] = px.bar(
                pclass_survival, 
                x='pclass', 
                y='count', 
                color='survived',
                title='Supervivencia por Clase', 
                labels={'pclass': 'Clase', 'count': 'Cantidad', 'survived': 'Supervivencia'},
                color_discrete_map={0: 'red', 1: 'green'})
            plots['pclass_survival'].update_layout(barmode='group')
    except Exception as e:
        st.error(f"Error al crear el gráfico de supervivencia por clase: {e}")

    try:
        #boxplot fare vs pclass
        if 'fare' in df.columns and 'pclass' in df.columns:
            plots['fare_pclass'] = px.box(
                df, 
                x='pclass', 
                y='fare', 
                title='Distribución de Tarifas por Clase', 
                labels={'pclass': 'Clase', 'fare': 'Tarifa'})
            plots['fare_pclass'].update_layout(showlegend=False)
    except Exception as e:
        st.error(f"Error al crear el gráfico de distribución de tarifas por clase: {e}")

    try:
        # supervivencia por puerto de embarque
        if 'embarked' in df.columns and 'survived' in df.columns:
            embarked_survival = df.groupby(['embarked', 'survived']).size().reset_index(name='count')
            plots['embarked_survival'] = px.bar(
                embarked_survival, 
                x='embarked', 
                y='count', 
                color='survived',
                title='Supervivencia por Puerto de Embarque', 
                labels={'embarked': 'Puerto de Embarque', 'count': 'Cantidad', 'survived': 'Supervivencia'},
                color_discrete_map={0: 'red', 1: 'green'})
            plots['embarked_survival'].update_layout(barmode='group')
    except Exception as e:
        st.error(f"Error al crear el gráfico de supervivencia por puerto de embarque: {e}")
    
    try:
        # heatmap de correlación
        if df.select_dtypes(include=[np.number]).shape[1] > 1:
            corr = df.select_dtypes(include=[np.number]).corr()
            fig_corr = go.Figure(data=go.Heatmap(
                z=corr.values,
                x=corr.columns,
                y=corr.columns,
                colorscale='Viridis'))
            fig_corr.update_layout(title='Mapa de Calor de Correlación')
            plots['correlation_heatmap'] = fig_corr
    except Exception as e:
        st.error(f"Error al crear el mapa de calor de correlación: {e}")

    return plots

#---------------------------Personalized graphs function-------------------------------
def create_personalized_plots(df, x_col, y_col, plot_type, hue_col=None):
    """Crea gráficos personalizados basados en la selección del usuario."""
    personalized_plots = {}

    try:
        if plot_type == 'Scatter Plot':
            fig = px.scatter(df, x=x_col, y=y_col, color=hue_col, title=f'Scatter Plot de {y_col} vs {x_col}')
        elif plot_type == 'Box Plot':
            fig = px.box(df, x=x_col, y=y_col, color=hue_col, title=f'Box Plot de {y_col} vs {x_col}')
        elif plot_type == 'Histogram':
            fig = px.histogram(df, x=x_col, color=hue_col, title=f'Histograma de {x_col}')
        elif plot_type == 'Bar Plot':
            fig = px.bar(df, x=x_col, y=y_col, color=hue_col, title=f'Bar Plot de {y_col} vs {x_col}')
        else:
            st.warning("Tipo de gráfico no soportado.")
            return {}

        personalized_plots['custom_plot'] = fig
    except Exception as e:
        st.error(f"Error al crear el gráfico personalizado: {e}")

    return personalized_plots

#---------------------------MAIN FUNCTION---------------------------------------
def main():
    '''Función principal para ejecutar la aplicación Streamlit.'''

    #title
    st.title("🚢 Análisis Exploratorio de Datos del Titanic")
    st.markdown('---')
    st.markdown("Este dashboard permite explorar los datos del Titanic y visualizar estadísticas clave mediante gráficos interactivos.")

    #sidebar for file upload
    st.sidebar.header("Upload Data")
    uploaded_file = st.sidebar.file_uploader("Sube tu archivo CSV", type=["csv"], 
                                           help="Sube un archivo CSV con los datos del Titanic. Si no subes ningún archivo, se cargarán los datos por defecto.")

    #load data
    default_file = "data/titanic_clean.csv"
    df = load_data(file_path=default_file, upload_file=uploaded_file)

    if df is None or df.empty:
        st.warning("No se pudieron cargar los datos. Por favor, verifica el archivo.")
        return
    
    #Crear filtros
    filters = create_filters(df)

    #Aplicar filtros
    filtered_df = apply_filters(df, filters)

    #Verificar si el DataFrame filtrado está vacío
    if filtered_df.empty:
        st.warning("No hay datos que coincidan con los filtros seleccionados.")
        return
    
    #Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Datos", "EDA", "Métricas", "Gráficos Personalizados"])

    #Tab 1: Mostrar datos
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            n_rows = st.slider("Número de filas a mostrar", 1, min(100, len(filtered_df)), 5)
        with col2:
            show_info = st.checkbox("Mostrar información del DataFrame")

        #display data
        st.subheader("Datos del Titanic")
        st.dataframe(filtered_df.head(n_rows))

        #additional info
        if show_info:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Información del DataFrame**")
                buffer = []
                filtered_df.info(buf=buffer)
                s = "\n".join(buffer)
                st.text(s)
            with col2:
                st.markdown("**Estadísticas Descriptivas**")
                st.dataframe(filtered_df.describe().T)
        
        #download button
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Descargar datos filtrados como CSV",
            data=csv,
            file_name='titanic_filtered_data.csv',
            mime='text/csv',
            help="Descarga los datos filtrados en un archivo CSV."
        )

    #Tab 2: EDA
    with tab2:
        st.header("Análisis Exploratorio de Datos (EDA)")
        st.dataframe(filtered_df.describe(), use_container_width=True)
        
        #Gráficos EDA
        st.subheader("Gráficos de EDA")
        plots = create_eda_plots(filtered_df)
        
        #organizarlos
        if plots:
            col1, col2 = st.columns(2)

            with col1:
                if 'age_distribution' in plots:
                    st.plotly_chart(plots['age_distribution'], use_container_width=True)
                if 'fare_pclass' in plots:
                    st.plotly_chart(plots['fare_pclass'], use_container_width=True)
            
            with col2:
                if 'sex_survival' in plots:
                    st.plotly_chart(plots['sex_survival'], use_container_width=True)
                if 'pclass_survival' in plots:
                    st.plotly_chart(plots['pclass_survival'], use_container_width=True)
            
            if 'embarked_survival' in plots:
                st.plotly_chart(plots['embarked_survival'], use_container_width=True)
                
            if 'correlation_heatmap' in plots:
                st.plotly_chart(plots['correlation_heatmap'], use_container_width=True)
    
    #Tab 3: Métricas
    with tab3:
        st.header("Métricas Clave")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_passengers = len(filtered_df)
            st.metric("Total de Pasajeros", total_passengers)

        with col2:
            if 'survived' in filtered_df.columns:
                survival_rate = (filtered_df['survived'].sum() / total_passengers) * 100
                st.metric("Tasa de Supervivencia (%)", f"{survival_rate:.2f}%")
            else:
                st.metric("Tasa de Supervivencia (%)", "N/A")

        with col3:
            if 'age' in filtered_df.columns:
                average_age = filtered_df['age'].mean()
                st.metric("Edad Promedio", f"{average_age:.2f} años")
            else:
                st.metric("Edad Promedio", "N/A")

        with col4:
            if 'fare' in filtered_df.columns:
                average_fare = filtered_df['fare'].mean()
                st.metric("Tarifa Promedio", f"${average_fare:.2f}")
            else:
                st.metric("Tarifa Promedio", "N/A")

    #Tab 4: Gráficos Personalizados
    with tab4:
        st.header("Gráficos Personalizados")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            plot_type = st.selectbox("Tipo de Gráfico", ['Scatter Plot', 'Box Plot', 'Histogram', 'Bar Plot'])

        with col2:
            x_col = st.selectbox("Eje X", options=filtered_df.columns.tolist())

        with col3:
            if plot_type in ['Scatter Plot', 'Box Plot', 'Bar Plot']:
                y_options = filtered_df.select_dtypes(include=[np.number]).columns.tolist()
                y_col = st.selectbox("Eje Y", options=y_options) if y_options else None
            else:
                y_col = None
                
        with col4:
            hue_options = ['None'] + filtered_df.select_dtypes(include=['object', 'category']).columns.tolist()
            hue_col = st.selectbox("Columna de Color (Hue)", options=hue_options)
            if hue_col == 'None':
                hue_col = None

        #Validar y crear gráfico
        if st.button("Crear Gráfico"):
            if plot_type in ['Scatter Plot', 'Box Plot', 'Bar Plot'] and (x_col is None or y_col is None):
                st.warning("Por favor, selecciona tanto el eje X como el eje Y para este tipo de gráfico.")
            elif plot_type == 'Histogram' and x_col is None:
                st.warning("Por favor, selecciona el eje X para el histograma.")
            else:
                personalized_plots = create_personalized_plots(filtered_df, x_col, y_col, plot_type, hue_col)
                if 'custom_plot' in personalized_plots:
                    st.plotly_chart(personalized_plots['custom_plot'], use_container_width=True)
                else:
                    st.info("No se pudo crear el gráfico personalizado.")

if __name__ == "__main__":
    main()
