# capstone-opsticket-extractor

`OpsTicket-Extractor`: sistem klasifikasi dan ekstraksi tiket operasional terstruktur ke format JSON tervalidasi menggunakan data sintetis dan teranonimisasi penuh (`Unit_Operasional_A`, `Layanan_Gudang`).

## Teknik & Batasan Desain
- **3 Teknik Terpilih:** Few-shot prompting, templating + validasi skema Pydantic (`TicketOutput`) + maksimal 1x repair retry, serta caching dan alur ringkas.
- **Sengaja Tidak Dipakai:** RAG dan Chain-of-Thought / chaining panjang (menghindari latensi dan biaya tambahan).

## Struktur Repositori
- `README.md`
- `prompts/v1/`, `prompts/v2/`, dan `prompts/CHANGELOG.md`
- `src/schemas.py` dan `src/app.py`
- `eval/testset.csv`, `eval/regression.md`, dan `eval/results/summary.md`
- `docs/security-checklist.md`, `docs/bias-audit.md`, dan `docs/cost-estimate.md`
- `demo/video-link.md`

## Cara Menjalankan dari Nol
1. Pastikan Python 3.10+ terpasang.
2. Pasang dependensi: `pip install pydantic`
3. Jalankan skrip utama: `python -m src.app`
