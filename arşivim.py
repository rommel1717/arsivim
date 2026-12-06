import streamlit as st

st.set_page_config(page_title="Arşivim", page_icon="🎵")
st.title("🎵 Arşivim")
st.caption("arsivim.streamlit.app — Kişisel müzik arşivinizden dosya indirme arayüzü.")

tracks = [
    {
        "title": "Örnek Parça 1",
        "artist": "Sanatçı Adı",
        "url": "https://github.com/KULLANICI_ADI/DEPO_ADI/releases/download/v1.0/ornek-parca-1.mp3",
    },
    {
        "title": "Örnek Parça 2",
        "artist": "Sanatçı Adı",
        "url": "https://github.com/KULLANICI_ADI/DEPO_ADI/releases/download/v1.0/ornek-parca-2.mp3",
    },
]

query = st.text_input("Parça veya sanatçı ara", placeholder="Aramaya başlayın...")

filtered = [
    t for t in tracks
    if query.lower() in t["title"].lower() or query.lower() in t["artist"].lower()
]

if not filtered:
    st.info("Eşleşen parça bulunamadı.")
else:
    for track in filtered:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"**{track['title']}**  \n*{track['artist']}*")
        with col2:
            st.link_button("İndir", track["url"], use_container_width=True)
