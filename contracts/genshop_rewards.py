# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
# GenShop Studio — Intelligent Contract reward pool prototipe.
# Reward proporsional dari pool nyata berdasarkan skor kualitas + views
# terverifikasi. TIDAK ada janji token/APY tetap. Pool menipis -> reward turun.
from genlayer import *
import json


class GenShopRewards(gl.Contract):
    pool: u256
    total_score: u256
    videos: TreeMap[str, str]  # video_id -> JSON metadata
    claimed: TreeMap[str, bool]

    def __init__(self, initial_pool: int):
        self.pool = u256(initial_pool)
        self.total_score = u256(0)

    @gl.public.write
    def register_video(self, video_id: str, title: str, url: str) -> None:
        # Anti-spam: satu video_id sekali, URL wajib https.
        assert video_id not in self.videos, "video sudah terdaftar"
        assert url.startswith("https://"), "url harus https"
        self.videos[video_id] = json.dumps({
            "title": title, "url": url, "creator": str(gl.message.sender_address),
            "score": 0, "views": 0, "reviewed": False,
        })

    @gl.public.write
    def review_video(self, video_id: str, verified_views: int) -> None:
        # Nilai kualitas dari halaman video (web + LLM, equivalence principle).
        meta = json.loads(self.videos[video_id])
        assert not meta["reviewed"], "sudah direview"

        def evaluate() -> str:
            page = gl.nondet.web.render(meta["url"], mode="text")
            prompt = (
                "Nilai kualitas video produk ini 0-100 dari halaman berikut. "
                "Balas hanya angka. Halaman: " + page[:4000]
            )
            return gl.nondet.exec_prompt(prompt).strip()

        score = int(gl.eq_principle.strict_eq(evaluate))
        assert 0 <= score <= 100
        # Skor akhir: kualitas dominan, views dibatasi agar anti view-botting.
        capped_views = min(verified_views, 10000)
        final = score * 10 + capped_views // 100
        meta.update({"score": final, "views": verified_views, "reviewed": True})
        self.videos[video_id] = json.dumps(meta)
        self.total_score += u256(final)

    @gl.public.view
    def allocation(self, video_id: str) -> int:
        # reward = pool * skor / total_skor. Tidak pernah melebihi pool.
        meta = json.loads(self.videos[video_id])
        if self.total_score == 0 or not meta["reviewed"]:
            return 0
        return int(self.pool) * meta["score"] // int(self.total_score)

    @gl.public.write
    def claim(self, video_id: str) -> int:
        # Satu kali klaim per video, hanya kreatornya.
        meta = json.loads(self.videos[video_id])
        assert str(gl.message.sender_address) == meta["creator"], "bukan kreator"
        assert video_id not in self.claimed, "sudah diklaim"
        amount = self.allocation(video_id)
        self.claimed[video_id] = True
        self.pool -= u256(amount)
        return amount

    @gl.public.view
    def get_video(self, video_id: str) -> str:
        return self.videos[video_id]
