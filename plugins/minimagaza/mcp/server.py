"""
MiniMagaza Connector — sahte (demo) musteri destek verisi sunan MCP sunucusu.

Bu sunucu HICBIR gercek sisteme baglanmaz. Tum veriler asagidaki
URUNLER / SIPARISLER / IADELER sozluklerinde tutulan ornek (sahte) verilerdir.

Gercege gecerken degisecek TEK sey bu uc sozluktur: yerlerine kendi
veritabanin ya da uygulamanin API'siyle konusan kodu koyarsin. Araclarin
(tool) isimleri ve imzalari ayni kalabilir; Claude tarafinda hicbir sey
degismez.

Calistirma (genelde Claude Code otomatik baslatir):
    pip install -r requirements.txt
    python server.py
"""

import os

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

# Transport, ortam degiskeniyle secilir:
#   stdio            -> Claude Code / yerel kullanim (varsayilan)
#   streamable-http  -> claude.ai gibi uzak (remote) connector'lar icin HTTP
#   sse              -> eski SSE tabanli istemciler icin
MCP_TRANSPORT = os.environ.get("MCP_TRANSPORT", "stdio").strip().lower()
MCP_HOST = os.environ.get("MCP_HOST", "127.0.0.1")
MCP_PORT = int(os.environ.get("MCP_PORT", "8765"))

# Uzak (remote) HTTP modunda istek bir ters proxy (Caddy) arkasindan gelir; Host
# basligi public alan adi olur (orn. mcp.saregent.com), localhost degil. SDK'nin
# varsayilan DNS-rebinding korumasi bu host'u reddedip 421 dondurur. Bu yalnizca
# sahte veri sunan, salt-okunur bir demo oldugu icin korumayi gevsetiyoruz.
_security = TransportSecuritySettings(enable_dns_rebinding_protection=False)

mcp = FastMCP("minimagaza", host=MCP_HOST, port=MCP_PORT, transport_security=_security)


# ---------------------------------------------------------------------------
# SAHTE VERI  (gercege gecerken sadece bu bolum degisir)
# ---------------------------------------------------------------------------

# Urun kodu -> urun bilgisi
URUNLER = {
    "TS-001": {"ad": "Klasik Beyaz Tisort", "stok": 42, "fiyat": 199.90},
    "TS-002": {"ad": "Siyah Oversize Tisort", "stok": 0, "fiyat": 249.90},
    "PNT-100": {"ad": "Slim Fit Kot Pantolon", "stok": 7, "fiyat": 549.90},
    "SWT-220": {"ad": "Kapusonlu Sweatshirt", "stok": 15, "fiyat": 399.90},
    "AYK-330": {"ad": "Spor Ayakkabi", "stok": 3, "fiyat": 899.90},
}

# Siparis no -> siparis bilgisi
SIPARISLER = {
    "1001": {
        "musteri": "Ayse Y.",
        "urunler": ["TS-001", "PNT-100"],
        "durum": "kargoda",
        "kargo_takip": "YK123456789TR",
        "tahmini_teslim": "2026-06-13",
    },
    "1002": {
        "musteri": "Mehmet K.",
        "urunler": ["SWT-220"],
        "durum": "hazirlaniyor",
        "kargo_takip": None,
        "tahmini_teslim": "2026-06-15",
    },
    "1003": {
        "musteri": "Zeynep A.",
        "urunler": ["AYK-330"],
        "durum": "teslim edildi",
        "kargo_takip": "YK987654321TR",
        "tahmini_teslim": "2026-06-09",
    },
}

# Iade no -> iade talebi bilgisi
IADELER = {
    "IADE-501": {"siparis": "1003", "urun": "AYK-330", "sebep": "Numara kucuk geldi", "durum": "beklemede"},
    "IADE-502": {"siparis": "1001", "urun": "TS-001", "sebep": "Rengi begenilmedi", "durum": "onaylandi"},
    "IADE-503": {"siparis": "1002", "urun": "SWT-220", "sebep": "Kumas kalitesi", "durum": "beklemede"},
}


# ---------------------------------------------------------------------------
# ARACLAR (TOOLS) — Claude bunlari cagirir
# ---------------------------------------------------------------------------

@mcp.tool()
def stok_durumu(urun_kodu: str) -> dict:
    """Bir urunun stok adedini, adini ve fiyatini dondurur.

    Args:
        urun_kodu: Urun kodu, ornegin "TS-002".
    """
    kod = urun_kodu.strip().upper()
    urun = URUNLER.get(kod)
    if urun is None:
        return {"bulundu": False, "mesaj": f"{kod} kodlu urun bulunamadi."}
    return {
        "bulundu": True,
        "urun_kodu": kod,
        "ad": urun["ad"],
        "stok": urun["stok"],
        "stokta_var": urun["stok"] > 0,
        "fiyat_tl": urun["fiyat"],
    }


@mcp.tool()
def siparis_durumu(siparis_no: str) -> dict:
    """Bir siparisin durumunu, kargo takip numarasini ve tahmini teslim tarihini dondurur.

    Args:
        siparis_no: Siparis numarasi, ornegin "1001".
    """
    no = siparis_no.strip()
    siparis = SIPARISLER.get(no)
    if siparis is None:
        return {"bulundu": False, "mesaj": f"{no} numarali siparis bulunamadi."}

    # Urun kodlarini okunabilir adlara cevir
    urun_adlari = [URUNLER.get(k, {}).get("ad", k) for k in siparis["urunler"]]
    return {
        "bulundu": True,
        "siparis_no": no,
        "musteri": siparis["musteri"],
        "urunler": urun_adlari,
        "durum": siparis["durum"],
        "kargo_takip": siparis["kargo_takip"],
        "tahmini_teslim": siparis["tahmini_teslim"],
    }


@mcp.tool()
def iadeleri_listele(durum: str = "") -> dict:
    """Iade taleplerini listeler. 'durum' verilirse ona gore suzer.

    Args:
        durum: Istege bagli filtre. Ornek: "beklemede" ya da "onaylandi".
               Bos birakilirsa tum iadeler doner.
    """
    filtre = durum.strip().lower()
    sonuc = []
    for iade_no, iade in IADELER.items():
        if filtre and iade["durum"].lower() != filtre:
            continue
        sonuc.append({
            "iade_no": iade_no,
            "siparis_no": iade["siparis"],
            "urun": URUNLER.get(iade["urun"], {}).get("ad", iade["urun"]),
            "sebep": iade["sebep"],
            "durum": iade["durum"],
        })
    return {"adet": len(sonuc), "filtre": filtre or "yok", "iadeler": sonuc}


@mcp.tool()
def urunleri_listele() -> dict:
    """Tum urunleri kod, ad, stok ve fiyat bilgisiyle listeler."""
    urunler = [
        {
            "urun_kodu": kod,
            "ad": u["ad"],
            "stok": u["stok"],
            "stokta_var": u["stok"] > 0,
            "fiyat_tl": u["fiyat"],
        }
        for kod, u in URUNLER.items()
    ]
    return {"adet": len(urunler), "urunler": urunler}


if __name__ == "__main__":
    # MCP_TRANSPORT'a gore calisir. streamable-http modunda MCP ucu
    # http://MCP_HOST:MCP_PORT/mcp adresinde acilir (claude.ai bu adrese baglanir).
    if MCP_TRANSPORT in ("streamable-http", "http"):
        mcp.run(transport="streamable-http")
    elif MCP_TRANSPORT == "sse":
        mcp.run(transport="sse")
    else:
        mcp.run()
