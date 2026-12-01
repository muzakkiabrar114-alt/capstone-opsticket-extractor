import hashlib, json, time
from pydantic import ValidationError
from src.schemas import TicketOutput

INPUT_RATE_1M = 0.15
OUTPUT_RATE_1M = 0.68
PREFIX_TOKENS_V2 = 240
OUTPUT_TOKENS_EST = 75

class OpsTicketSystem:
    def __init__(self, version: str = "v2", enable_cache: bool = True):
        self.version = version
        self.enable_cache = enable_cache
        self.cache = {}

    def _call_model(self, text: str, force_invalid: bool = False) -> str:
        time.sleep(0.02)
        if force_invalid:
            return "INVALID_JSON_OUTPUT"
        low = text.lower()
        if "keluhan" in low or "terlambat" in low:
            kat, prio = "keluhan_layanan", "tinggi"
        elif "rekap" in low or "data" in low:
            kat, prio = "permintaan_data", "rendah"
        elif "stok" in low or "antrean" in low:
            kat, prio = "kendala_operasional", "tinggi"
        else:
            kat, prio = "lainnya", "sedang"
        if self.version == "v1" and "antrean" in low:
            prio = "sedang"
        ents = [e for e in ["Unit_Operasional_A", "Layanan_Gudang"] if e.lower() in low]
        return json.dumps({"kategori": kat, "prioritas": prio, "ringkasan": "Tiket operasional terproses secara terstruktur.", "entitas_anonim": ents})

    def process(self, text: str, force_invalid: bool = False) -> dict:
        t0 = time.perf_counter()
        if not text or not text.strip():
            raise ValueError("Input tiket tidak boleh kosong.")
        clean = text.strip()[:1000]
        key = hashlib.sha256(f"{self.version}:{clean}".encode("utf-8")).hexdigest()
        if self.enable_cache and key in self.cache:
            return {"data": self.cache[key], "calls": 0, "cache_hit": True, "latency_ms": round((time.perf_counter() - t0) * 1000, 2), "cost_usd": 0.0}
        calls = 1
        raw = self._call_model(clean, force_invalid=force_invalid)
        try:
            parsed = TicketOutput.model_validate_json(raw)
        except ValidationError:
            calls += 1
            raw = self._call_model(f"Perbaiki JSON valid: {clean}", force_invalid=False)
            parsed = TicketOutput.model_validate_json(raw)
        out = parsed.model_dump()
        self.cache[key] = out
        prefix_tok = 90 if self.version == "v1" else PREFIX_TOKENS_V2
        in_tok = prefix_tok + max(1, len(clean) // 4)
        cost = round(((in_tok * calls / 1_000_000) * INPUT_RATE_1M) + ((OUTPUT_TOKENS_EST * calls / 1_000_000) * OUTPUT_RATE_1M), 8)
        return {"data": out, "calls": calls, "cache_hit": False, "latency_ms": round((time.perf_counter() - t0) * 1000, 2), "cost_usd": cost}

if __name__ == "__main__":
    app = OpsTicketSystem(version="v2", enable_cache=True)
    print("1. Masukan baru:", app.process("Antrean pemuatan di Layanan_Gudang tersendat sejak pagi."))
    print("2. 1x Repair Retry:", app.process("Ada keluhan keterlambatan pada Unit_Operasional_A.", force_invalid=True))
    print("3. Cache Hit:", app.process("Antrean pemuatan di Layanan_Gudang tersendat sejak pagi."))
