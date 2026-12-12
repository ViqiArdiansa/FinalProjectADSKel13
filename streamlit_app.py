import base64
import json
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Terjemahan FinalProjectADS", page_icon="📓", layout="wide")

DATA_FILE = Path(__file__).with_name("translation_data.json")


@st.cache_data
def load():
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


if not DATA_FILE.exists():
    st.error("File translation_data.json tidak ditemukan. Letakkan di folder yang sama dengan streamlit_app.py.")
    st.stop()

D = load()
cells = D["cells"]

st.title(D["title"])
st.caption(f"Terjemahan lengkap {len(cells)} sel notebook: "
           f"{sum(c['type']=='markdown' for c in cells)} teks, {sum(c['type']=='code' for c in cells)} kode, "
           f"{sum(k=='img' for c in cells for k,_ in c['outs'])} grafik.")

with st.sidebar:
    st.header("Navigasi")
    page = st.radio("Bagian", ["Catatan penerjemah", "Glosarium", "Deskripsi dataset", "Isi notebook"])
    if page == "Isi notebook":
        show_code = st.checkbox("Tampilkan kode", True)
        show_out = st.checkbox("Tampilkan keluaran", True)
        kind = st.radio("Jenis sel", ["Semua", "Teks (markdown)", "Kode"])
        lo, hi = st.slider("Rentang sel", 1, len(cells), (1, len(cells)))
        q = st.text_input("Cari kata").strip().lower()

if page == "Catatan penerjemah":
    st.subheader("Catatan penerjemah")
    st.write("Narasi, komentar kode, label grafik, dan keluaran notebook ini ternyata **sudah berbahasa Indonesia**. "
             "Satu-satunya teks naratif berbahasa Inggris adalah deskripsi dataset (pratinjau “Desk Data 2.txt” pada sel 2), "
             "dan bagian itu diterjemahkan penuh. Judul “Data Understanding” dan “Visualisasi General” diindonesiakan, "
             "dan beberapa judul sel berupa fragmen huruf kecil diberi huruf kapital awal. Selebihnya isi dipertahankan apa adanya.")
    st.write("Yang sengaja tidak diterjemahkan: kode Python, nama variabel, kolom dan tabel, istilah statistik baku, "
             "serta nilai data seperti nama jenis atraksi, karena mengubahnya akan mengubah makna atau merusak kode.")

elif page == "Glosarium":
    st.subheader("Glosarium istilah")
    for a, b in D["terms"]:
        st.markdown(f"**{a}** — {b}")
    st.subheader("Padanan jenis destinasi")
    st.table({"Nama dalam data": [t[0] for t in D["types"]], "Padanan Indonesia": [t[1] for t in D["types"]]})

elif page == "Deskripsi dataset":
    st.subheader("Deskripsi dataset (sel 2)")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("##### Terjemahan Indonesia")
        st.text(D["desc_id"])
    with c2:
        st.markdown("##### Teks asli (Inggris)")
        st.text(D["desc_en"])
    st.info(D["desc_note"])

else:
    shown = 0
    for c in cells:
        if not lo <= c["no"] <= hi:
            continue
        if kind == "Teks (markdown)" and c["type"] != "markdown":
            continue
        if kind == "Kode" and c["type"] != "code":
            continue
        blob = (c["src"] + " ".join(v for k, v in c["outs"] if k == "text")).lower()
        if q and q not in blob:
            continue
        shown += 1
        st.markdown(f"`Sel {c['no']} · {'Teks' if c['type']=='markdown' else 'Kode'}`")
        if c["type"] == "markdown":
            st.markdown(c["src"])
        else:
            if show_code:
                st.code(c["src"].strip("\n") or "(sel kosong)", language="python")
            if show_out:
                for k, v in c["outs"]:
                    if k == "text":
                        st.code(v, language=None)
                    else:
                        st.image(base64.b64decode(v[1]), caption=v[0])
        st.divider()
    if not shown:
        st.warning("Tidak ada sel yang cocok dengan filter.")
    else:
        st.caption(f"Menampilkan {shown} sel.")
