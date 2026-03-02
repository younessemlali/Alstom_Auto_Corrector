import streamlit as st
import re
import base64
import requests
import json
from lxml import etree
from datetime import datetime
from io import BytesIO

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="ALSTOM · XML Corrector",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');

:root {
    --bg: #0d0f14;
    --surface: #151820;
    --surface2: #1c2030;
    --border: #2a2f3e;
    --accent: #00d4ff;
    --accent2: #ff6b35;
    --success: #00e676;
    --warning: #ffab00;
    --error: #ff5252;
    --text: #e8eaf0;
    --text2: #8892a4;
    --mono: 'IBM Plex Mono', monospace;
    --sans: 'IBM Plex Sans', sans-serif;
}

* { font-family: var(--sans); }
html, body, [class*="css"] { background: var(--bg); color: var(--text); }

.stApp { background: var(--bg); }

/* Header */
.main-header {
    padding: 2rem 0 1.5rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 2rem;
}
.main-header h1 {
    font-family: var(--mono);
    font-size: 1.4rem;
    font-weight: 600;
    color: var(--accent);
    letter-spacing: 0.1em;
    margin: 0;
}
.main-header p {
    color: var(--text2);
    font-size: 0.85rem;
    margin: 0.3rem 0 0;
    font-family: var(--mono);
}

/* Cards */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}
.card-title {
    font-family: var(--mono);
    font-size: 0.75rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--text2);
    margin-bottom: 1rem;
}

/* Diff blocks */
.diff-block {
    background: var(--surface2);
    border-radius: 6px;
    padding: 1rem;
    margin-bottom: 0.75rem;
    border-left: 3px solid var(--border);
    font-family: var(--mono);
    font-size: 0.82rem;
}
.diff-block.changed { border-left-color: var(--accent); }
.diff-before {
    color: var(--error);
    text-decoration: line-through;
    opacity: 0.7;
}
.diff-after { color: var(--success); }
.diff-label {
    font-size: 0.7rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text2);
    margin-bottom: 0.4rem;
}

/* Stats */
.stat-row { display: flex; gap: 1rem; margin-bottom: 1.5rem; }
.stat-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem 1.5rem;
    flex: 1;
    text-align: center;
}
.stat-number {
    font-family: var(--mono);
    font-size: 2rem;
    font-weight: 600;
    line-height: 1;
}
.stat-number.ok { color: var(--success); }
.stat-number.warn { color: var(--warning); }
.stat-number.info { color: var(--accent); }
.stat-label {
    font-size: 0.75rem;
    color: var(--text2);
    margin-top: 0.3rem;
    font-family: var(--mono);
    letter-spacing: 0.05em;
}

/* Badge */
.badge {
    display: inline-block;
    padding: 0.15rem 0.6rem;
    border-radius: 4px;
    font-family: var(--mono);
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.05em;
}
.badge-ok { background: rgba(0,230,118,0.15); color: var(--success); }
.badge-warn { background: rgba(255,171,0,0.15); color: var(--warning); }
.badge-error { background: rgba(255,82,82,0.15); color: var(--error); }

/* Buttons override */
.stButton > button {
    background: var(--surface2) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
    font-family: var(--mono) !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.05em !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    background: rgba(0,212,255,0.05) !important;
}

/* Primary button */
.primary-btn > button {
    background: var(--accent) !important;
    color: #000 !important;
    border-color: var(--accent) !important;
    font-weight: 600 !important;
}
.primary-btn > button:hover {
    background: #00b8d9 !important;
    color: #000 !important;
}

/* GitHub button */
.github-btn > button {
    background: rgba(255,107,53,0.1) !important;
    color: var(--accent2) !important;
    border-color: var(--accent2) !important;
}
.github-btn > button:hover {
    background: rgba(255,107,53,0.2) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: var(--surface) !important;
    border: 2px dashed var(--border) !important;
    border-radius: 8px !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--accent) !important;
}

/* Inputs */
.stTextInput > div > div > input,
.stTextInput > div > div > input:focus {
    background: var(--surface2) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
    font-family: var(--mono) !important;
    font-size: 0.85rem !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }

/* Expander */
.streamlit-expanderHeader {
    background: var(--surface2) !important;
    font-family: var(--mono) !important;
    font-size: 0.82rem !important;
    border-radius: 6px !important;
}

/* Alert overrides */
.stAlert { border-radius: 6px !important; }

/* Divider */
hr { border-color: var(--border) !important; opacity: 0.5; }

/* Code */
code {
    font-family: var(--mono) !important;
    background: var(--surface2) !important;
    color: var(--accent) !important;
    padding: 0.1rem 0.4rem !important;
    border-radius: 3px !important;
    font-size: 0.82rem !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# CORE FUNCTIONS
# ─────────────────────────────────────────────

NS = 'http://ns.hr-xml.org/2004-08-02'

def parse_xml(content_bytes):
    parser = etree.XMLParser(encoding='iso-8859-1', recover=True)
    return etree.parse(BytesIO(content_bytes), parser)

def detect_position_status(tree):
    """Retourne la liste des PositionStatus trouvés avec leur statut."""
    results = []
    root = tree.getroot()
    for elem in root.iter(f'{{{NS}}}PositionStatus'):
        code_el = elem.find(f'{{{NS}}}Code')
        desc_el = elem.find(f'{{{NS}}}Description')
        code_val = (code_el.text or "").strip() if code_el is not None else ""
        desc_val = (desc_el.text or "").strip() if desc_el is not None else ""

        # Chercher le parent pour le contexte
        parent = elem.getparent()
        parent_tag = parent.tag.split('}')[-1] if parent is not None else "?"

        match = re.match(r'^(\d+)\s*-\s*(.+)$', code_val)
        if match:
            results.append({
                "status": "non_conforme",
                "code_actuel": code_val,
                "desc_actuel": desc_val,
                "code_corrige": match.group(1).strip(),
                "desc_corrigee": match.group(2).strip(),
                "parent": parent_tag,
                "elem": elem,
            })
        else:
            results.append({
                "status": "conforme",
                "code_actuel": code_val,
                "desc_actuel": desc_val,
                "code_corrige": code_val,
                "desc_corrigee": desc_val,
                "parent": parent_tag,
                "elem": elem,
            })
    return results

def appliquer_corrections(tree, detections):
    """Applique les corrections sur le tree lxml."""
    count = 0
    for d in detections:
        if d["status"] != "non_conforme":
            continue
        elem = d["elem"]
        code_el = elem.find(f'{{{NS}}}Code')
        desc_el = elem.find(f'{{{NS}}}Description')

        if code_el is not None:
            code_el.text = d["code_corrige"]

        if desc_el is not None:
            desc_el.text = d["desc_corrigee"]
        else:
            # Créer Description si absente
            new_desc = etree.SubElement(elem, f'{{{NS}}}Description')
            new_desc.text = d["desc_corrigee"]

        count += 1
    return count

def export_xml_bytes(tree):
    buf = BytesIO()
    tree.write(buf, xml_declaration=True, encoding='iso-8859-1', pretty_print=True)
    return buf.getvalue()

def push_to_github(content_bytes, filename, token, repo, branch="main", folder="corriges"):
    """Push un fichier sur GitHub via l'API."""
    url = f"https://api.github.com/repos/{repo}/contents/{folder}/{filename}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    encoded = base64.b64encode(content_bytes).decode()
    # Vérifier si le fichier existe déjà (pour le SHA)
    sha = None
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        sha = r.json().get("sha")

    payload = {
        "message": f"🔧 Correction PositionStatus - {filename} [{datetime.now().strftime('%Y-%m-%d %H:%M')}]",
        "content": encoded,
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha

    r = requests.put(url, headers=headers, data=json.dumps(payload))
    return r.status_code in (200, 201), r.json()


# ─────────────────────────────────────────────
# SIDEBAR - CONFIG GITHUB
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 1rem 0 0.5rem;">
        <p style="font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; 
                  letter-spacing: 0.15em; text-transform: uppercase; 
                  color: #8892a4; margin-bottom: 1rem;">⚙ Configuration GitHub</p>
    </div>
    """, unsafe_allow_html=True)

    github_token = st.text_input(
        "Token GitHub (PAT)",
        type="password",
        placeholder="ghp_xxxxxxxxxxxx",
        help="Personal Access Token avec droits repo"
    )
    github_repo = st.text_input(
        "Repository",
        placeholder="username/alstom-xml",
        help="Format : username/nom-du-repo"
    )
    github_branch = st.text_input("Branche", value="main")
    github_folder = st.text_input("Dossier de destination", value="corriges")

    st.markdown("---")
    st.markdown("""
    <p style="font-family: 'IBM Plex Mono', monospace; font-size: 0.7rem; 
              color: #8892a4; line-height: 1.6;">
    📖 <strong style="color: #e8eaf0;">Comment créer un token ?</strong><br>
    GitHub → Settings → Developer Settings → Personal Access Tokens → 
    Tokens (classic) → Generate new token → cocher <code>repo</code>
    </p>
    """, unsafe_allow_html=True)

    github_ready = bool(github_token and github_repo)
    if github_ready:
        st.success("✅ GitHub configuré")
    else:
        st.warning("⚠️ GitHub non configuré")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>// ALSTOM · XML CORRECTOR</h1>
    <p>Correcteur automatique de PositionStatus · Interfaces XML Pixid v7.4.4</p>
</div>
""", unsafe_allow_html=True)

# ── Upload
st.markdown('<div class="card-title">01 · UPLOAD DU FICHIER XML</div>', unsafe_allow_html=True)
uploaded = st.file_uploader(
    "Déposez votre fichier XML contrat Alstom",
    type=["xml"],
    label_visibility="collapsed"
)

if uploaded:
    content = uploaded.read()
    filename = uploaded.name

    # Parse
    try:
        tree = parse_xml(content)
    except Exception as e:
        st.error(f"❌ Erreur de parsing XML : {e}")
        st.stop()

    # Détection
    detections = detect_position_status(tree)
    non_conformes = [d for d in detections if d["status"] == "non_conforme"]
    conformes = [d for d in detections if d["status"] == "conforme"]

    st.markdown("---")

    # ── Stats
    st.markdown('<div class="card-title">02 · ANALYSE</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="stat-row">
        <div class="stat-box">
            <div class="stat-number info">{len(detections)}</div>
            <div class="stat-label">PositionStatus détectés</div>
        </div>
        <div class="stat-box">
            <div class="stat-number {'warn' if non_conformes else 'ok'}">{len(non_conformes)}</div>
            <div class="stat-label">Non conformes</div>
        </div>
        <div class="stat-box">
            <div class="stat-number ok">{len(conformes)}</div>
            <div class="stat-label">Déjà conformes</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not detections:
        st.info("ℹ️ Aucune balise `PositionStatus` trouvée dans ce fichier.")
        st.stop()

    # ── Visualisation diff
    st.markdown("---")
    st.markdown('<div class="card-title">03 · VISUALISATION DES CORRECTIONS</div>', unsafe_allow_html=True)

    if non_conformes:
        for i, d in enumerate(non_conformes, 1):
            st.markdown(f"""
            <div class="diff-block changed">
                <div class="diff-label">#{i} · Contexte : {d['parent']}</div>
                <div class="diff-before">
                    &lt;Code&gt;{d['code_actuel']}&lt;/Code&gt;<br>
                    &lt;Description/&gt;
                </div>
                <div style="color: #8892a4; font-size: 0.75rem; margin: 0.3rem 0;">↓ corrigé en</div>
                <div class="diff-after">
                    &lt;Code&gt;{d['code_corrige']}&lt;/Code&gt;<br>
                    &lt;Description&gt;{d['desc_corrigee']}&lt;/Description&gt;
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="diff-block">
            <div class="diff-after">✅ Tous les PositionStatus sont déjà conformes — aucune correction nécessaire.</div>
        </div>
        """, unsafe_allow_html=True)

    if conformes:
        with st.expander(f"Voir les {len(conformes)} PositionStatus déjà conformes"):
            for d in conformes:
                st.markdown(f"""
                <div class="diff-block">
                    <div class="diff-label">Contexte : {d['parent']} · <span class="badge badge-ok">CONFORME</span></div>
                    <code>&lt;Code&gt;{d['code_actuel']}&lt;/Code&gt; &lt;Description&gt;{d['desc_actuel']}&lt;/Description&gt;</code>
                </div>
                """, unsafe_allow_html=True)

    # ── Actions
    if non_conformes:
        st.markdown("---")
        st.markdown('<div class="card-title">04 · APPLIQUER & EXPORTER</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns([2, 2, 3])

        with col1:
            if st.button("🔧 Appliquer les corrections", use_container_width=True):
                st.session_state["corrected"] = True
                # Appliquer
                n = appliquer_corrections(tree, detections)
                xml_corrige = export_xml_bytes(tree)
                st.session_state["xml_corrige"] = xml_corrige
                st.session_state["filename_corrige"] = filename.replace(".xml", "_CORRIGE.xml")
                st.session_state["n_corrections"] = n
                st.success(f"✅ {n} correction(s) appliquée(s) !")

        if st.session_state.get("corrected"):
            xml_bytes = st.session_state["xml_corrige"]
            fname = st.session_state["filename_corrige"]
            n = st.session_state["n_corrections"]

            with col2:
                st.download_button(
                    label="⬇️ Télécharger le XML corrigé",
                    data=xml_bytes,
                    file_name=fname,
                    mime="application/xml",
                    use_container_width=True
                )

            with col3:
                if github_ready:
                    if st.button("🐙 Pousser sur GitHub", use_container_width=True):
                        with st.spinner("Push en cours..."):
                            success, response = push_to_github(
                                xml_bytes,
                                fname,
                                github_token,
                                github_repo,
                                github_branch,
                                github_folder
                            )
                        if success:
                            file_url = response.get("content", {}).get("html_url", "")
                            st.success(f"✅ Fichier poussé sur GitHub !")
                            if file_url:
                                st.markdown(f"[🔗 Voir sur GitHub]({file_url})")
                        else:
                            msg = response.get("message", str(response))
                            st.error(f"❌ Erreur GitHub : {msg}")
                else:
                    st.markdown("""
                    <div style="padding: 0.6rem 1rem; background: rgba(255,171,0,0.08); 
                                border: 1px solid rgba(255,171,0,0.3); border-radius: 6px;
                                font-size: 0.8rem; color: #ffab00; font-family: 'IBM Plex Mono', monospace;">
                        ⚠️ Configurez GitHub dans le panneau latéral pour activer le push.
                    </div>
                    """, unsafe_allow_html=True)

            # Aperçu XML corrigé
            st.markdown("---")
            with st.expander("📄 Aperçu du XML corrigé (50 premières lignes)"):
                lines = xml_bytes.decode('iso-8859-1', errors='replace').split('\n')[:50]
                st.code('\n'.join(lines), language='xml')

else:
    # État vide
    st.markdown("""
    <div style="text-align: center; padding: 4rem 2rem; 
                border: 1px dashed #2a2f3e; border-radius: 12px; 
                background: #151820; margin-top: 1rem;">
        <div style="font-size: 3rem; margin-bottom: 1rem;">📂</div>
        <p style="font-family: 'IBM Plex Mono', monospace; color: #8892a4; font-size: 0.9rem;">
            Aucun fichier chargé.<br>
            <span style="color: #00d4ff;">Déposez un fichier XML</span> pour commencer l'analyse.
        </p>
        <p style="font-family: 'IBM Plex Mono', monospace; color: #4a5568; font-size: 0.75rem; margin-top: 1rem;">
            Format attendu : ctr_in_*.xml · Encodage ISO-8859-1 · HR-XML SIDES
        </p>
    </div>
    """, unsafe_allow_html=True)
