# estilo.py
# Solo cambia cómo se VE la página (colores, letras, tarjetas). No toca el análisis ni la base de datos.
# Paleta: crema y blanco (fondo) + carbón y dorado (barra lateral y detalles).
import streamlit as st
import streamlit.components.v1 as components

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Jost:wght@300;400;500&display=swap');

:root {
  --crema: #FAF6EF;  --crema2: #F1EADF;  --carbon: #1F1B18;
  --oro: #B08D57;    --oro-claro: #D8BC85;
  --texto: #2B2623;  --borde: #E6DCCB;
}

.stApp { background: var(--crema); }

/* Letra del texto: fina y limpia (no se aplica a los íconos de Streamlit) */
.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button,
[data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"] {
  font-family: 'Jost', 'Helvetica Neue', Arial, sans-serif;
  font-weight: 400;
}
.block-container { padding-top: 2rem; max-width: 1100px; }
footer { visibility: hidden; }
hr { border-color: var(--borde) !important; }

h1, h2, h3, h4 {
  font-family: 'Cormorant Garamond', Georgia, serif !important;
  font-weight: 600;
  color: #3A2F27 !important;
  letter-spacing: .4px;
}
h2 { border-bottom: 1px solid var(--borde); padding-bottom: .35rem; }

/* Encabezado principal */
.hero { text-align: center; padding: 1.6rem 1rem 1rem; }
.hero .detalle { font-size: .75rem; font-weight: 500; letter-spacing: .26em; text-transform: uppercase; color: var(--oro); }
.hero .marca { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 4rem; font-weight: 600;
               color: #3A2F27; margin: .3rem 0 0; line-height: 1.1; }
.hero .marca span { color: var(--oro); }
.hero .linea { width: 72px; height: 2px; background: var(--oro); margin: .9rem auto; }
.hero .lema { font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic; color: #6B5D50; font-size: 1.3rem; }

/* Barra lateral: oscura con detalles dorados */
[data-testid="stSidebar"] { background: var(--carbon); border-right: 2px solid var(--oro); }
[data-testid="stSidebar"] * { color: #F3EBDD; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
  color: var(--oro-claro) !important; font-family: 'Cormorant Garamond', Georgia, serif !important; border: 0;
}
[data-testid="stSidebar"] hr { border-color: #3A332D !important; }

/* Botones dorados */
.stButton > button, .stDownloadButton > button {
  background: var(--oro); color: #1F1B18; border: 0; border-radius: 999px;
  padding: .55rem 1.4rem; font-weight: 500; letter-spacing: .6px; transition: all .2s ease;
}
.stButton > button p, .stDownloadButton > button p { color: inherit !important; }
.stButton > button:hover, .stDownloadButton > button:hover {
  background: #967640; color: #fff; transform: translateY(-1px); box-shadow: 0 4px 14px rgba(176,141,87,.35);
}

/* Tarjetas */
[data-testid="stMetric"] {
  background: #fff; border: 1px solid var(--borde); border-radius: 14px;
  padding: 1rem 1.2rem; box-shadow: 0 2px 10px rgba(60,45,30,.05);
}
[data-testid="stExpander"] { background: #fff; border: 1px solid var(--borde) !important; border-radius: 14px; }
[data-testid="stFileUploaderDropzone"] { background: #fff; border: 2px dashed var(--oro); border-radius: 16px; }
[data-testid="stImage"] img { border-radius: 14px; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* ---------- EFECTOS: entrada suave, brillos al pasar el mouse ---------- */
@keyframes kb-aparece { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes kb-barrido { from { left: -120%; } to { left: 140%; } }
@keyframes kb-oro { from { background-position: 0% center; } to { background-position: 200% center; } }


/* "Tech" con brillo dorado que se mueve */
.hero .marca span {
  background: linear-gradient(90deg, #B08D57, #EBD9AE, #B08D57);
  background-size: 100% auto; -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent;
}

/* Botones: destello que cruza al pasar el mouse y se "hunden" al hacer click */
.stButton > button, .stDownloadButton > button { position: relative; overflow: hidden; }
.stButton > button::before, .stDownloadButton > button::before {
  content: ''; position: absolute; top: 0; left: -120%; width: 60%; height: 100%;
  background: linear-gradient(120deg, transparent, rgba(255,255,255,.6), transparent);
  transform: skewX(-20deg); pointer-events: none;
}
.stButton > button:hover::before, .stDownloadButton > button:hover::before { animation: kb-barrido .9s ease; }
.stButton > button:active, .stDownloadButton > button:active { transform: scale(.96); }

/* Tarjetas, fotos y zona de subir foto: se elevan y brillan en dorado */
[data-testid="stMetric"], [data-testid="stExpander"], [data-testid="stFileUploaderDropzone"],
[data-testid="stImage"] img, [data-testid="stDataFrame"] {
  transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
}
[data-testid="stMetric"]:hover, [data-testid="stExpander"]:hover {
  transform: translateY(-3px); border-color: var(--oro) !important;
  box-shadow: 0 8px 22px rgba(176,141,87,.28);
}
[data-testid="stImage"] img:hover { transform: scale(1.02); box-shadow: 0 10px 28px rgba(176,141,87,.35); }
[data-testid="stFileUploaderDropzone"]:hover {
  border-style: solid; background: #FFFCF6; box-shadow: 0 0 0 4px rgba(216,188,133,.25), 0 8px 22px rgba(176,141,87,.25);
}
[data-testid="stSidebar"] [role="radiogroup"] label { transition: transform .2s ease, color .2s ease; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { transform: translateX(4px); color: var(--oro-claro); }

/* Chispas (las crea el script al hacer click o mover el mouse) */
.kb-chispa {
  position: fixed; pointer-events: none; z-index: 99999; color: #D8BC85; line-height: 1;
  text-shadow: 0 0 8px rgba(216,188,133,.95), 0 0 16px rgba(176,141,87,.6);
  animation: kb-vuela .85s ease-out forwards;
}
@keyframes kb-vuela {
  from { opacity: 1; transform: translate(-50%, -50%) scale(1) rotate(0deg); }
  to   { opacity: 0; transform: translate(calc(-50% + var(--dx)), calc(-50% + var(--dy))) scale(.3) rotate(140deg); }
}

/* El script de los brillos no debe ocupar espacio */
[data-testid="stElementContainer"]:has(iframe[height="0"]) { position: absolute; width: 0; height: 0; overflow: hidden; }

/* Si la persona pidió menos movimiento en su dispositivo, se apagan las animaciones */
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition: none !important; }
}
</style>
"""

ENCABEZADO = """
<div class="hero">
  <div class="detalle">Análisis de piel · Visión por computadora · Cruelty-Free</div>
  <div class="marca">K-Beauty <span>Tech</span></div>
  <div class="linea"></div>
  <div class="lema">Scan your face to see it in its full glory</div>
</div>
"""

JS_BRILLOS = """
<script>
(function () {
  var ESTELA = false;           // pon true para activar las chispitas al mover el mouse
  var p = window.parent;
  if (!p || p.__kbBrillos) return;
  p.__kbBrillos = true;
  var doc = p.document;

  function chispa(x, y, tam, dx, dy, simbolo) {
    var el = doc.createElement('span');
    el.className = 'kb-chispa';
    el.textContent = simbolo;
    el.style.left = x + 'px';
    el.style.top = y + 'px';
    el.style.fontSize = tam + 'px';
    el.style.setProperty('--dx', dx + 'px');
    el.style.setProperty('--dy', dy + 'px');
    doc.body.appendChild(el);
    setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 900);
  }

  // Click: explosión de chispas doradas
  doc.addEventListener('click', function (e) {
    for (var i = 0; i < 10; i++) {
      var ang = (Math.PI * 2 * i) / 10 + Math.random() * 0.5;
      var dist = 30 + Math.random() * 40;
      chispa(e.clientX, e.clientY, 10 + Math.random() * 12,
             Math.cos(ang) * dist, Math.sin(ang) * dist, i % 3 === 0 ? '✧' : '✦');
    }
  }, true);

  // Mover el mouse: estela suave de chispitas
  if (ESTELA) {
    var ultimo = 0;
    doc.addEventListener('mousemove', function (e) {
      var ahora = Date.now();
      if (ahora - ultimo < 70) return;
      ultimo = ahora;
      chispa(e.clientX, e.clientY, 7 + Math.random() * 6,
             (Math.random() - 0.5) * 24, 10 + Math.random() * 16, '✦');
    }, true);
  }
})();
</script>
"""


def aplicar_estilo():
    st.markdown(CSS, unsafe_allow_html=True)
    components.html(JS_BRILLOS, height=0)   # chispas al hacer click y al mover el mouse


def encabezado():
    st.markdown(ENCABEZADO, unsafe_allow_html=True)