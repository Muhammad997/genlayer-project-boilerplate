# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
from dataclasses import dataclass


@allow_storage
@dataclass
class Order:
    buyer: str
    seller: str
    amount: u256  # satuan terkecil stablecoin testnet
    description: str
    evidence_url: str
    status: str  # created | funded | released | refunded | disputed


class PayEscrow(gl.Contract):
    """
    Escrow pembayaran dunia nyata di GenLayer (testnet).

    Alur: pembeli buat order -> dana stablecoin testnet dikunci di lapisan
    pembayaran -> penjual kirim bukti (URL resi/foto) -> Intelligent
    Contract menilai bukti via web+LLM (equivalence principle) ->
    dana dilepas ke penjual atau dikembalikan ke pembeli.

    Patuh aturan:
    - Hanya testnet, tanpa dana asli pada prototipe ini.
    - Tidak ada janji hasil/APY; ini escrow, bukan investasi.
    - Transfer token dilakukan lapisan pembayaran terpisah setelah audit;
      kontrak ini mencatat keputusan dan status.
    """

    owner: Address
    counter: u256
    orders: TreeMap[u256, Order]

    def __init__(self):
        self.owner = gl.message.sender_address
        self.counter = u256(0)

    @gl.public.write
    def create_order(self, seller: str, amount: u256, description: str) -> u256:
        oid = self.counter
        self.counter = oid + u256(1)
        self.orders[oid] = Order(
            buyer=str(gl.message.sender_address),
            seller=seller,
            amount=amount,
            description=description,
            evidence_url="",
            status="created",
        )
        return oid

    @gl.public.write
    def fund(self, oid: u256) -> None:
        o = self.orders[oid]
        assert o.status == "created", "status tidak valid"
        assert str(gl.message.sender_address) == o.buyer, "hanya pembeli"
        # Lapisan pembayaran memverifikasi deposit stablecoin testnet
        # sebelum memanggil fund() pada implementasi produksi.
        o.status = "funded"
        self.orders[oid] = o

    @gl.public.write
    def submit_evidence(self, oid: u256, evidence_url: str) -> None:
        o = self.orders[oid]
        assert o.status == "funded", "order belum didanai"
        assert str(gl.message.sender_address) == o.seller, "hanya penjual"
        o.evidence_url = evidence_url
        self.orders[oid] = o

    @gl.public.write
    def resolve(self, oid: u256) -> str:
        o = self.orders[oid]
        assert o.status == "funded" and o.evidence_url, "bukti belum ada"

        def nondet() -> str:
            page = gl.nondet.web.render(o.evidence_url, mode="text")
            task = (
                "Apakah bukti ini menunjukkan pesanan terpenuhi? "
                f"Pesanan: {o.description}\nBukti:\n{page[:4000]}\n"
                "Balas HANYA RELEASE atau REFUND."
            )
            return gl.nondet.exec_prompt(task).strip().upper()

        verdict = gl.eq_principle.strict_eq(nondet)
        o.status = "released" if verdict == "RELEASE" else "refunded"
        self.orders[oid] = o
        return o.status

    @gl.public.view
    def get_order(self, oid: u256) -> Order:
        return self.orders[oid]
