from urllib.parse import quote
import requests
import streamlit as st

st.set_page_config(page_title="Arşivim", page_icon="🎵")
st.title("🎵 Arşivim")
st.caption("Depo: rommel1717/arsivim — Dal: MÜZİK + Yayınlanan Release'ler")

REPO = "rommel1717/arsivim"
BRANCH = "MÜZİK"
AUDIO_EXTENSIONS = (".mp3", ".wav", ".flac", ".m4a", ".ogg", ".wma", ".aac", ".opus")


def collect_from_contents(repo: str, branch: str, path: str = ""):
    encoded_branch = quote(branch, safe="")
    api_url = (
        f"https://api.github.com/repos/{repo}/contents/{path}"
        if path
        else f"https://api.github.com/repos/{repo}/contents"
    )
    resp = requests.get(api_url, params={"ref": branch}, timeout=15)
    if resp.status_code != 200:
        return []

    items = resp.json()
    if not isinstance(items, list):
        return []

    found = []
    for item in items:
        item_type = item.get("type")
        name = item.get("name", "")
        item_path = item.get("path", "")
        if item_type == "dir":
            found.extend(collect_from_contents(repo, branch, item_path))
        elif item_type == "file" and name.lower().endswith(AUDIO_EXTENSIONS):
            raw_url = f"https://raw.githubusercontent.com/{repo}/{encoded_branch}/{quote(item_path)}"
            found.append(
                {
                    "title": name,
                    "source": f"Dal: {branch}",
                    "url": raw_url,
                }
            )
    return found


def collect_from_releases(repo: str):
    api_url = f"https://api.github.com/repos/{repo}/releases"
    resp = requests.get(api_url, timeout=15)
    if resp.status_code != 200:
        return []

    found = []
    for release in resp.json():
        if release.get("draft"):
            continue
        tag = release.get("tag_name") or release.get("name") or "Release"
        for asset in release.get("assets", []):
            name = asset.get("name", "")
            dl_url = asset.get("browser_download_url", "")
            if name.lower().endswith(AUDIO_EXTENSIONS) and dl_url:
                found.append(
                    {
                        "title": name,
                        "source": f"Release: {tag}",
                        "url": dl_url,
                    }
                )
    return found


@st.cache_data(ttl=30)
def load_tracks(repo: str, branch: str):
    branch_tracks = collect_from_contents(repo, branch)
    release_tracks = collect_from_releases(repo)

    # Aynı URL tekrar eklenmesin
    seen_urls = set()
    combined = []
    for item in release_tracks + branch_tracks:
        if item["url"] not in seen_urls:
            seen_urls.add(item["url"])
            combined.append(item)
    return combined


col_search, col_btn = st.columns([5, 1])
with col_search:
    query = st.text_input("Parça ara", placeholder="Şarkı adı veya kaynak ara...")
with col_btn:
    st.write("")
    st.write("")
    if st.button("Yenile", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

try:
    tracks = load_tracks(REPO, BRANCH)
except Exception as exc:
    st.error(f"Dosyalar okunurken hata oluştu: {exc}")
    st.stop()

filtered = [
    t
    for t in tracks
    if query.lower() in t["title"].lower() or query.lower() in t["source"].lower()
]

if not filtered:
    st.info(
        "`rommel1717/arsivim` deposunun `MÜZİK` dalında veya yayınlanmış (Draft olmayan) "
        "Release'lerinde ses dosyası bulunamadı. Release içinde **Publish release** "
        "basıldığından ve dosya uzantısının `.mp3`, `.flac`, `.wav`, `.m4a`, `.ogg` "
        "olduğundan emin olun."
    )
else:
    for track in filtered:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"**{track['title']}**  \n*{track['source']}*")
        with col2:
            st.link_button("İndir", track["url"], use_container_width=True)
