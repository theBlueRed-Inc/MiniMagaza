# MiniMagaza — Ornek Connector + Plugin + Marketplace

Bu repo, **sahte veriyle** calisan eksiksiz bir denemedir. Amaci, hic gercek
sisteme dokunmadan tum akisi gormeni saglamak:

> **Skill** (nasil davranilacagi) + **Connector** (veriyi getiren) → **Plugin** (kutu) → **Marketplace** (dagitim)

Her sey calisinca, ayni iskelete kendi gercek sistemini takariz.

---

## 1) Klasorde ne var? (her dosya ne ise yarar)

```
MiniMagaza/  (repo koku = marketplace)
├── .claude-plugin/
│   └── marketplace.json        <- MARKETPLACE: "bende su plugin'ler var" listesi
└── plugins/
    └── minimagaza/
        ├── .claude-plugin/
        │   └── plugin.json      <- PLUGIN: kutunun kunyesi (isim, surum, neyi icerir)
        ├── skills/
        │   └── musteri-destek/
        │       └── SKILL.md     <- SKILL: Claude'a "musteriye nasil cevap ver" talimati
        └── mcp/
            ├── server.py        <- CONNECTOR: sahte stok/siparis/iade verisini acan kucuk servis
            └── requirements.txt
```

Tek cumlede: **SKILL.md** ne yapacagini soyler, **server.py** veriyi getirir,
**plugin.json** bu ikisini bir kutuya koyar, **marketplace.json** kutuyu dagitir.

> Not: MCP connector, `plugin.json` icindeki `mcpServers` alaniyla baglanir;
> bu yuzden ayri bir `.mcp.json` dosyasina gerek yok.

---

## 2) Yerelde denemek (kendi bilgisayarinda)

Bunun icin bilgisayarinda **Python 3** ve **Claude Code** olmali.

**Adim 1 — Connector'in calismasi icin paketi kur:**
```bash
pip install -r plugins/minimagaza/mcp/requirements.txt
```

**Adim 2 — Marketplace'i Claude Code'a yerelden ekle** (bu klasorun icindeyken):
```bash
/plugin marketplace add .
```

**Adim 3 — Plugin'i kur:**
```bash
/plugin install minimagaza@minimagaza-marketplace
```

**Adim 4 — Dene.** Claude'a sunu sor:
- "TS-002 stokta var mi?"
- "1001 numarali siparis nerede?"
- "Bekleyen iadeleri goster"

Claude artik `server.py` icindeki sahte veriden gercek cevap ceker ve
`SKILL.md`'deki ton/kurallarla yanitlar.

> macOS / Linux notu: Bazi sistemlerde komut `python` degil `python3`'tur.
> Connector calismazsa `plugin.json` icindeki `"command": "python"` satirini
> `"python3"` yapabilirsin.

---

## 3) Herkese acmak (public repo)

Bu repo **public** olarak yayinlandi. Artik linki bilen herkes sunu calistirip kurabilir:

```bash
/plugin marketplace add theBlueRed-Inc/MiniMagaza
/plugin install minimagaza@minimagaza-marketplace
```

> NOT: Public repo = "acik ama kendi kosende durur". Bu, plugin'in
> **Anthropic'in resmi vitrininde** otomatik cikacagi anlamina GELMEZ.
> Oraya girmek ayri bir basvuru ve guvenlik/dogrulama taramasi ister.

---

## 4) Ucret durumu

- Marketplace + plugin mekanizmasi **ucretsizdir** (sadece git uzerinden dagitim).
  Indirme basina ucret yok, komisyon yok.
- Tek olasi maliyetler: (a) kendi *custom connector* eklemek icin en az Pro plan,
  (b) gercek sistemde connector'i internette barindirma masrafi (yerel denemede yok).

---

## 5) Sahte veriden gercege gecmek

Hazir oldugunda tek degisecek dosya: **`plugins/minimagaza/mcp/server.py`**.
Icindeki `URUNLER`, `SIPARISLER`, `IADELER` sozluklerinin yerine kendi
veritabanina / kullandigin uygulamanin API'sine baglanan kod gelir. Araclarin
isimleri ve SKILL.md ayni kalabilir; sadece "veri nereden geliyor" kismi degisir.
