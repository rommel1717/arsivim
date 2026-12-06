import requests
import streamlit as st

st.set_page_config(page_title="Arşivim", page_icon="🎵")
st.title("🎵 Arşivim")
st.caption("GitHub Release üzerindeki müzik dosyaları otomatik listelenir.")

# İsterseniz varsayılan depoyu aşağıya yazın veya ekrandaki kutudan girin:
DEFAULT_REPO = ""
AUDIO_EXTENSIONS = (".mp3", ".wav", ".flac", ".m4a", ".ogg")

repo_input = st.text_input(
    "GitHub Depo (kullanici-adi/depo-adi)",
    value=DEFAULT_REPO,
    placeholder="Örn: mehmet/muzik-arsivim",
).strip()


@st.cache_data(ttl=60)
def get_release_tracks(repo: str):
    url = f"https://api.github.com/repos/{repo}/releases"
    response = requests.get(url, timeout=15)
    if response.status_code == 404:
        return [], "Depo bulunamadı veya özel (private). Kullanıcı adı/depo adını ve Public görünürlüğünü kontrol edin."
    response.raise_for_status()
    releases = response.json()

    tracks = []
    for release in releases:
        if release.get("draft"):
            continue
        for asset in release.get("assets", []):
            name = asset.get("name", "")
            download_url = asset.get("browser_download_url", "")
            if name.lower().endswith(AUDIO_EXTENSIONS) and download_url:
                tracks.append(
                    {
                        "title": name,
                        "release": release.get("tag_name", ""),
                        "url": download_url,
                    }
                )
    return tracks, None


if not repo_input or "/" not in repo_input:
    st.info("Devam etmek için `kullanici-adi/depo-adi` biçiminde GitHub deponuzu girin.")
    st.stop()

try:
    tracks, error_msg = get_release_tracks(repo_input)
except Exception as exc:
    st.error(f"Bağlantı hatası: {exc}")
    st.stop()

if error_msg:
    st.warning(error_msg)
    st.stop()

query = st.text_input("Parça ara", placeholder="Dosya veya etiket ara...")

filtered = [
    t for t in tracks
    if query.lower() in t["title"].lower() or query.lower() in t["release"].lower()
]

if not filtered:
    st.info("Yayınlanmış bir release içinde ses dosyası bulunamadı.")
else:
    for track in filtered:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"**{track['title']}**  \n*{track['release']}*")
        with col2:
            st.link_button("İndir", track["url"], use_container_width=True)
