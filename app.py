import streamlit as st

st.set_page_config(
    page_title="Calculadora de Subastas BOE España - Gastos y Rentabilidad",
    page_icon="⚖️",
    layout="centered",
)
st.markdown('<meta name="google-site-verification" content="O3IhCJu0Q_oPmTRNmmE2AnEl1iuU_1ROvwE3BNfvsMI" />', unsafe_allow_html=True)

# Tipo general orientativo de ITP para vivienda usada (%). Revisado en diciembre de 2026.
ITP_CCAA = {
    "Andalucía": 7.0,
    "Aragón": 8.0,
    "Asturias": 8.0,
    "Baleares": 8.0,
    "Canarias": 6.5,
    "Cantabria": 9.0,
    "Castilla-La Mancha": 9.0,
    "Castilla y León": 8.0,
    "Cataluña": 10.0,
    "Comunidad Valenciana": 9.0,
    "Extremadura": 8.0,
    "Galicia": 8.0,
    "Madrid": 6.0,
    "Murcia": 7.75,
    "Navarra": 6.0,
    "País Vasco": 4.0,
    "La Rioja": 7.0,
    "Ceuta y Melilla": 6.0,
}

# A partir de estos importes el tipo general sube
UMBRAL_TRAMOS = {
    "Aragón": 400_000,
    "Asturias": 300_000,
    "Baleares": 400_000,
    "Castilla y León": 250_000,
    "Cataluña": 600_000,
    "Comunidad Valenciana": 1_000_000,
    "Extremadura": 360_000,
}

# (porcentaje sobre el valor de subasta, mínimo en euros)
DEPOSITOS = {
    "Judicial, procedimiento iniciado desde el 3/4/2025": (20.0, 1000.0),
    "Judicial, procedimiento anterior al 3/4/2025": (5.0, 0.0),
    "Hacienda (5 %)": (5.0, 0.0),
    "Hacienda (10 %)": (10.0, 0.0),
    "Notarial": (5.0, 0.0),
}

# Pon aquí la URL completa de cada producto. Los botones vacíos no se muestran.
ENLACES = {
    "🏠 Subastas BOE Inmuebles España": "https://apify.com/furry_chital/subastas-boe-espana-inmuebles-y-precios",
    "🚗 Subastas BOE Vehículos y Flotas": "https://apify.com/furry_chital/subastas-boe-vehiculos-espana-coches-furgonetas-y-flotas",
    "🏗️ Subastas BOE Maquinaria y Bienes": "https://apify.com/furry_chital/subastas-boe-bienes-muebles-y-maquinaria-espana",
    "🏛️ Licitaciones Públicas (PLACSP)": "https://apify.com/furry_chital/licitaciones-publicas-espana-contratos-del-estado-placsp",
    "💶 Subvenciones y Ayudas (BDNS)": "https://apify.com/furry_chital/subvenciones-y-ayudas-publicas-espana-convocatorias-bdns",
    "🛡️ API Fiscal España (DNI/CIF/IBAN)": "https://rapidapi.com/programed232/api/api-fiscal-y-bancaria-espana-dni-nie-cif-e-iban",
}


def euros(x):
    """1234567.8 -> '1.234.567,80 €'"""
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"


st.title("⚖️ Calculadora de Rentabilidad en Subastas del BOE")
st.markdown(
    "Estima el **depósito para pujar**, el **ITP**, los gastos de adjudicación "
    "y tu **beneficio antes de impuestos sobre la ganancia**."
)

st.divider()

col1, col2 = st.columns(2)
with col1:
    ccaa = st.selectbox("Comunidad Autónoma del inmueble", list(ITP_CCAA))
    tipo_subasta = st.selectbox("Tipo de subasta", list(DEPOSITOS))
    valor_subasta = st.number_input("Valor de subasta según el anuncio (€)", min_value=0.0, value=150000.0, step=5000.0)
    valor_mercado = st.number_input("Valor real de mercado estimado (€)", min_value=5000.0, value=180000.0, step=5000.0)
    puja = st.number_input("Tu puja máxima prevista (€)", min_value=1000.0, value=115000.0, step=2500.0)

with col2:
    tipo_itp = st.number_input(
        "Tipo de ITP aplicable (%)", min_value=0.0, max_value=20.0,
        value=ITP_CCAA[ccaa], step=0.25, key=f"itp_{ccaa}",
    )
    cargas = st.number_input("Cargas anteriores que subsisten (€)", min_value=0.0, value=0.0, step=1000.0)
    reforma = st.number_input("Presupuesto reforma / toma de posesión (€)", min_value=0.0, value=8000.0, step=1000.0)
    gestion = st.number_input("Registro, gestoría y testimonio (€)", min_value=0.0, value=1800.0, step=200.0)
    gastos_venta = st.number_input("Gastos de venta posterior (€)", min_value=0.0, value=0.0, step=500.0)

if puja > UMBRAL_TRAMOS.get(ccaa, float("inf")):
    st.warning(f"En {ccaa} el ITP sube por tramos a partir de {euros(UMBRAL_TRAMOS[ccaa])}. Ajusta el tipo.")

porcentaje, minimo = DEPOSITOS[tipo_subasta]
deposito = max(valor_subasta * porcentaje / 100, minimo)
cuota_itp = puja * tipo_itp / 100
coste_total = puja + cargas + cuota_itp + gestion + reforma
beneficio = valor_mercado - gastos_venta - coste_total
rentabilidad = beneficio / coste_total * 100

st.divider()
st.subheader("📊 Resultado del análisis financiero")

m1, m2, m3 = st.columns(3)
m1.metric(f"Depósito ({porcentaje:g} %)", euros(deposito))
m2.metric(f"ITP ({tipo_itp:g} %)", euros(cuota_itp))
m3.metric("Inversión total", euros(coste_total))

m4, m5 = st.columns(2)
m4.metric("Beneficio antes de IRPF / Sociedades", euros(beneficio))
m5.metric("Rentabilidad sobre la inversión", f"{rentabilidad:.1f} %".replace(".", ","))

if rentabilidad >= 20:
    st.success("Margen estimado del 20 % o más. Verifica cargas y posesión antes de pujar.")
elif rentabilidad >= 10:
    st.info("Margen estimado moderado. Revisa bien el estado posesorio y las cargas.")
elif rentabilidad >= 0:
    st.warning("Margen ajustado: valora reducir tu puja máxima.")
else:
    st.error("Con estos datos la operación da pérdidas.")

st.caption(
    "El depósito es orientativo: manda el importe que figure en el anuncio, y forma parte del precio "
    "si ganas. Ceuta y Melilla tienen bonificaciones sobre el ITP, y existen tipos reducidos según el comprador."
)

activos = {texto: url for texto, url in ENLACES.items() if url}
if activos:
    st.divider()
    st.subheader("🚀 Descarga listados del BOE y licitaciones en Excel/CSV")
    columnas = st.columns(2)
    for i, (texto, url) in enumerate(activos.items()):
        columnas[i % 2].link_button(texto, url)

st.caption("Los cálculos son orientativos y no sustituyen el asesoramiento jurídico o fiscal profesional.")
