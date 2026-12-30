"""
backtest_web.py -- NS_MODE=fvg_sr (DEFAULT, FVG H1 + SUPPORT/RESISTANCE).
  FVG H1 bullish (low c3 > high c1) -> cari RESISTANCE sebelum FVG yang levelnya di dalam gap -> limit LONG di level itu, SL ujung bawah 2 candle pembentuknya.
  FVG H1 bearish -> cari SUPPORT di dalam gap -> limit SHORT, SL ujung atas 2 candle pembentuknya.
  Resistance = candle bullish lalu bearish, Support = bearish lalu bullish (level = CLOSE candle pertama).
  Env: RR (3), SR_TP (rr = TP 1:RR, default | ext = titik terjauh sejak FVG sampai limit terisi), SR_N (0 = tanpa syarat swing, default; >0 = swing kiri-kanan),
  SR_PREV_NO_GAP (1 = 1 candle sebelum candle 1 FVG tidak boleh masuk gap; body = cek body saja; 0 = mati).
  SR_CONFIRM (1 = level disentuh H1 -> candle searah -> di-engulfing candle searah (close lewati wick) -> limit di ujung wick candle acuan, SL wick seberangnya;
  0 = limit langsung di level). SR_SL (ext = SL di titik terjauh sejak level tersentuh sampai engulfing, default | a = wick candle acuan). SR_ENG_LEVEL (0 = mati, default | 1 = close engulfing harus di atas resistance / di bawah support). SR_ENG_NEXT (acak = candle mana pun yang meng-engulfing candle sebelumnya, default | bull | adjacent = engulfing harus candle tepat sesudah acuan | lock = candle searah pertama dikunci).
  SR_ALL (0 = hanya level yang paling dekat waktunya dengan FVG, default | 1 = semua level di area gap).
  SR_C3_SAME (1 = candle 3 FVG harus searah dengan candle 2). SR_BODY_SCOPE (all | prev). BODY sebelum FVG yang menembus gap harus support/resistance, kalau bukan = setup gagal. Entry Long harus di bawah harga live, Short di atas.
  SR_FRESH (1 = level belum pernah dilewati sebelum FVG), SR_PICK (recent = paling dekat waktunya | first = paling dulu tersentuh),
  SR_ENTRY = letak level S/R (both = close candle pertama, kalau di luar gap pakai ujung wick S/R, default | close = hanya close | wick = ujung wick | body = ujung body), SR_LOOKBACK (500 candle H1), SR_TTL_H (0 = limit menunggu tanpa batas), SR_SL_BUFFER_PCT (0.2 = pengaman SL 0,2% dari harga). SR_ENTRY_AT (close = close candle acuan, default | wick).

backtest_web.py -- NS_MODE=smc_simple (SMC SEDERHANA, bukan default lagi).
  H1: struktur = P lama DITEMBUS P baru lewat CLOSE (break, bukan sweep). Swing struktur (titik berlawanan di antara P lama dan P baru) di-break close = MSS -> bias langsung ganti.
  FVG: dari ujung swing struktur saat ini sampai titik tertinggi (Short: terendah), searah bias, belum pernah tersentuh. Gap FVG tersentuh (M5) -> cari struktur + MSS di M5
  (struktur lawan bias, MSS = close menembus swing). MSS M5 terbentuk -> entry MARKET di close candle MSS, SL ujung MSS, TP titik tertinggi (Short: terendah). Satu posisi dalam satu waktu.
  Env: SMC_SAMEDIR (1 = FVG searah baru sesudah FVG biasa tersentuh boleh entry biasa, TP di tertinggi, default | 0 = mati), SMC_ONLY_REV (1 = entry HANYA dari setup balikan, default | 0 = setup biasa juga entry), SMC_ONLY_REV_PARENT_RR (0 = syarat RR setup biasa tidak berlaku, default), SMC_REUSE_FVG (1 = sisa gap FVG yang sudah termakan sebagian dipakai: TP setup balikan + pemicu ulang M5, default | 0 = habis terpakai), SMC_PREV_TP (1 = hanya untuk SMC_BLOCK_ACTION=tp: entry fase MSS TP di gap FVG bias sebelumnya; default 0), SMC_BLOCK_ACTION (reverse = setup balikan melawan arah, default | tp = tetap entry dengan TP di gap halangan | skip = tidak entry), SMC_BLOCK_FVG (1 = jangan entry kalau ada FVG H1 berlawanan dari tertinggi sampai candle entry, default | 0 = mati), SMC_BLOCK_MODE (any | path), SMC_TRIG (gap = pemicu di tepi gap FVG, default | open2 = di OPEN candle kedua FVG H1), SMC_HEDGE (1 = Long dan Short dipantau dan boleh entry bersamaan, default | 0 = satu setup/posisi dalam satu waktu), SMC_LEGACY (FVG bias lama saat MSS H1: 0 = dibuang | 1 = semua tetap dipakai | 2 = hanya FVG 1 struktur sebelumnya, default), SMC_FVG_AFTER (0 = mati, default | 1 = FVG valid hanya kalau titik tertinggi ada SESUDAH candle ke-3 FVG), SMC_KEEP_ARMED (1 = monitoring M5 lanjut walau MSS H1 terjadi, entry dengan bias sebelumnya, default | 0 = gugur), SMC_FVG_ZONE (0 = sampai tertinggi, default | 1 = FVG hanya di zona swing struktur .. P yang di-break), SMC_WAIT_FVG (0 = FVG tersentuh langsung cari MSS M5, default | 1 = tunggu FVG H1 baru searah, pemicu di wick candle pertamanya), SMC_FVG_VOL (1 = per struktur hanya FVG dengan volume candle ke-2 terbesar, default mati | 0 = semua FVG), SMC_FIB (0 = mati, default; 0.5 = FVG harus di Fibonacci 50%-100%), SMC_FVG_PARTIAL (1 = boleh tertutup sebagian, default | 0 = fresh), SMC_FVG_PREV (1 = FVG struktur sebelumnya juga boleh, default | 0 = hanya struktur saat ini), SMC_FVG_C23 (1 = candle 2 dan 3 FVG harus searah, default mati), SMC_RR_MODE (extend|filter, dipakai bersama SMC_MIN_RR), SMC_H1_BREAK (close|wick), SMC_M5_BREAK (close|wick), SMC_TOUCH (wick|body), SMC_SL_BUFFER_PCT (0), SMC_MIN_RR (0). Data: taruh file TXT Bybit (mis. POLUSDT_5m_....txt) di folder ./data (atau DATA_DIR) -> dibaca langsung,
  dan kalau env SYMBOLS kosong, koin yang diuji = koin yang file TXT-nya ada. Endpoint /struktur.txt = struktur, break, MSS H1 per koin (?coin=XXXUSDT).

backtest_web.py -- NS_MODE=range_h1 (strategi RANGE CANDLE H1, bukan default lagi). RH_STRATEGY=fib (DEFAULT): candle range M + candle inside R (strict inside); tunggu BREAK = close di luar wick M (sweep tidak menggagalkan);
  minimal RH_MIN_CANDLES_BEFORE_BREAK=2 candle sesudah M tidak boleh break (break lebih awal = range dibuang). Break atas -> LONG: Fibonacci high M = 0%, low M = 100%, limit di kedalaman RH_FIB_LEVEL (0.618), SL = low M - 0.2%;
  break bawah -> SHORT: low M = 0%, high M = 100%, limit di kedalaman yang sama, SL = high M + 0.2%. TP = swing H1 terakhir sebelum limit tersentuh (fractal 1 kiri 1 kanan; Long swing high di sisi untung, Short swing low).
  RH_STRATEGY=body (limit di ujung body candle range) | fvg (limit di candle pertama FVG) | sweep (metode lama di bawah ini). RH_TP_MODE=extreme (TP pergerakan terjauh break sampai fill). RH_CANCEL_ON_RANGE=1 (limit batal kalau range baru terbentuk dulu).
  Metode sweep (RH_STRATEGY=sweep): Set NS_MODE=bias_sweep untuk kembali ke strategi lama (semua mode lama tidak diubah).
  ATURAN range_h1: candle M = candle range; candle R sesudah M yang INSIDE (high R < high M dan low R > low M, harga sama bukan inside) -> range atas/bawah = ujung wick M. Candle sebelum M tidak dipakai.
  Candle H1 berikutnya dibaca setelah CLOSE: wick melewati ujung range M = pengamatan selesai (cari range lain); close di luar wick R = break, hanya mematikan sisi itu (sisi lawan tetap diamati);
  wick melewati sisi R lalu close kembali di dalam R = SWEEP: sweep atas -> SHORT, sweep bawah -> LONG (dua arah: long dan short dari range yang sama boleh terjadi). Candle yang wick-nya menyapu dua sisi R:
  kalau satu sisi sudah dipakai/mati, dihitung sisi yang tersisa; kalau dua sisi masih tersedia = ambigu, diabaikan.
  ENTRY limit di ujung wick candle inside R sisi yang di-sweep (short di high R, long di low R), dipasang setelah candle sweep close, batal kalau ujung range lawan tersentuh dulu. SL = ujung wick candle sweep +/- 0.5%
  (RH_SL_BUFFER_PCT). EXIT (RH_EXIT_MODE): range_tp (DEFAULT) = tanpa TP awal; tiap kali range baru terbentuk (candle inside baru close) setelah limit terisi, TP dipasang di wick inside baru
  (Long: wick atas inside, Short: wick bawah inside) dan dipindah ke inside terbaru tiap ada range baru (RH_EXIT_TP_UPDATE=0 = hanya range baru pertama); exit di TP atau SL. tp = TP ujung wick lawan candle range M
  (versi lama). range = tanpa TP, ditutup di close candle inside range baru. Env: RH_SL_BUFFER_PCT (0.005), RH_SL_CAP_RANGE (0; 1 = SL tidak boleh melewati ujung range), RH_EXIT_MODE (range_tp|tp|range), RH_EXIT_TP_UPDATE (1), RH_TWO_WAY (1), RH_ENTRY_AT (inside|sweep), RH_SL_BASIS (sweep|entry),
  RH_INSIDE_STRICT (1), RH_BREAK_MODE (side|cancel), RH_M_NOT_INSIDE (0), RH_ORDER_TTL_H (0), RH_WAIT_MAX_H (0). ONE_POS_PER_DIR default 0 di mode ini (posisi searah boleh tumpang tindih). Endpoint /struktur.txt = daftar semua range
  dan kejadiannya per koin (?coin=XXXUSDT).

backtest_web.py -- bias_sweep + MSS M5 (BS_ENTRY=mss_m5, DEFAULT; BS_ENTRY=eng = cara lama sweep+engulfing). Bias H1 & pencarian low/high H1 tetap sama. Bedanya konfirmasi entry (Long; Short = cermin):
  1) Low H1 kandidat tersentuh (cek di M5: low M5 <= low H1). Ujung bawah M5 (P) = low terendah M5 di dalam candle H1 pemilik low itu.
  2) Swing = high tertinggi dari P sampai candle sentuh (BS_M5_SWFRAC=0 default: swing bebas = titik terjauh di antara P sebelumnya dan P terakhir tanpa syarat kiri-kanan; =1 swing wajib kiri-kanan 1-1; P selalu wajib kiri-kanan). Swing itu harus di-break (close M5 menembus) = MSS.
  3) Struktur bearish: kalau P bawah ditembus P M5 baru (swing low 1-1 yang lebih rendah), swing dihitung ulang = high tertinggi (valid 1-1) antara P lama dan P baru; itu yang harus di-break.
  4) MSS -> entry LIMIT di swing yang di-break (BS_M5_ENTRY=limit_sw, default; market = di close MSS; limit batal kalau TP tersentuh dulu), SL ujung MSS (low terendah dari P terakhir s/d MSS) + pengaman BS_M5_SLBUF% (default 0.2), TP titik tertinggi range H1. Batal kalau harga sampai titik tertinggi range / ujung bias tersentuh / bias berubah.
  5) Kalau kena SL: bias TIDAK berakhir. Cari low H1 baru yang LEBIH BAWAH dari low yang tadi disentuh -> disentuh -> MSS M5 -> limit lagi. Bias hanya selesai kalau titik tertinggi range tercapai atau H1 melakukan MSS+struktur melawan bias (BS_M5_ENDBREAK=1 = cara lama, ujung bias tersentuh ikut mengakhiri).
  SL: BS_M5_SLMODE=end (default) = ujung MSS; low_mss = low M5 kiri-1 kanan-1 terdekat ke belakang dari candle break (harus di bawah entry), kalau tidak ada = ujung MSS. Lalu + BS_M5_SLBUF%.
  6) BS_M5_MSS2=1 (default): setelah MSS-1 JANGAN entry. Tunggu ujung MSS-1 tersentuh; swing MSS-2 = high tertinggi dari candle break MSS-1 s/d candle ujung tersentuh (kiri-kanan 1); kalau bikin struktur bearish lagi (P baru menembus P bawah) swing dihitung ulang. Close menembus swing = MSS-2 -> limit di swing itu, SL ujung MSS-2 + BS_M5_SLBUF% (default 0.3), TP titik tertinggi range.
  SL default: ujung BODY candle ujung MSS (BS_M5_SLREF=body; wick = ujung wick), buffer BS_M5_SLBUF default 0.
  RR: hanya trade kalau RR rencana (limit->TP : limit->SL) >= BS_M5_MINRR (default 2). Di bawah itu limit tidak dipasang, low dianggap terpakai, cari low yang lebih bawah.
  FIBONACCI (BS_FIB=1 default): range pada struktur H1. 100% = ujung bawah struktur H1 terbaru (P baru yang menembus P lama sesudah bias; kalau belum ada = ujung bias), 0% = titik tertinggi range (Short: terendah). Struktur baru terbentuk -> 100% pindah ke low baru (range melebar). Low (kandidat) hanya dicari/dipakai kalau kedalamannya >= BS_FIB_DEPTH (0.5 = 50% range).
  Default sekarang: MSS satu kali (BS_M5_MSS2=0), tanpa filter RR (BS_M5_MINRR=0), SL ujung wick MSS buffer 0.
  WARM-UP: BS_WARMUP=100 candle H1 pertama tiap koin tidak ada trade. Fibonacci default 61.8% (BS_FIB_DEPTH). Fibonacci (strict) = pada struktur H1 aktif: 100% = ujung swing struktur TERBARU (struktur1, lalu pindah ke swing struktur2, dst), 0% = titik tertinggi/terendah range; low boleh melebihi 100% asal MSS lawan belum terjadi lebih dulu. Selama MSS lawan menunggu konfirmasi: tidak ada low baru/entry baru.
  RANTAI H1 SATU ARAH (BS_STRICT=1 default): bias Long hanya cari P high ditembus P high lebih tinggi (struktur bullish); swing low di antaranya di-break close = MSS short. Tidak ada MSS long saat bias Long (tidak ada refresh/reset). Struktur yang mengkonfirmasi bias tidak direset: swing-nya langsung jadi swing yang harus di-break untuk MSS lawan. Rantai low baru dimulai SETELAH MSS short, hanya untuk konfirmasi (struktur low) sebelum bias jadi Short. Bias Short kebalikannya. Fibonacci 100% tetap di ujung bias.
  MSS GAGAL (BS_PMFAIL_KEEP=1 default): kalau MSS yang menunggu struktur gagal (ujung MSS ter-break), rantai P bias tidak dihapus: P terakhir dipertahankan sehingga low/high baru yang melewatinya dihitung struktur (cara lama: kedua rantai dihapus dan P mulai dari nol, bisa membuat rantai terkunci berbulan-bulan).
  STRUKTUR H1 (BS_STRUCT_HIGHER=1 default): P high baru HARUS LEBIH TINGGI dari wick P high sebelumnya (Short: P low lebih rendah dari wick P low sebelumnya). 0 = cara lama (cukup menyentuh BODY P sebelumnya, MF_BODY).
  RENTANG FVG (BS_FVG_TO_SWING=1 default): FVG dicari dari ujung MSS sampai SWING struktur terakhir (batas zona), bukan sampai titik tertinggi; 'FVG terakhir' = FVG paling akhir di rentang itu yang MASIH VALID (belum tertutup) saat daftar dibangun (biasanya FVG yang disentuh swing struktur terakhir).
  STRUKTUR M5 SEJAK MASUK ZONA (BS_M5_FROM_ZONE=1 default, hanya berlaku jika BS_ZONE_FIRST=1): pencarian struktur M5 selalu dimulai sejak masuk zona; kalau tracker baru dibuat saat FVG tersentuh, candle M5 dibaca ulang dari masuk zona sampai FVG tersentuh.
  FVG TERAKHIR (BS_FVG_SKIP_LAST=always default): FVG terakhir yang masih valid di rentang ujung MSS -> swing struktur terakhir SELALU diabaikan (sweep atau bukan); 'sweep' = hanya saat struktur terakhir sweep; 'off' = semua FVG dipakai.
  STRUKTUR TERAKHIR SWEEP (BS_FVG_SKIP_LAST=sweep): kalau struktur H1 terakhir hanya sweep (P baru menembus P sebelumnya cuma lewat wick, tidak ada close H1 yang menembus), FVG terakhir di leg diabaikan; FVG lain tetap dipakai.
  MSS KEDULUAN (BS_M5_KEEP_CHAIN=1 default, hanya berlaku jika BS_ZONE_FIRST=1): MSS M5 yang terjadi sebelum FVG tersentuh tidak sah dan tidak membuang tracker; swing itu terpakai, P terakhir dipertahankan dan rantai dilanjutkan. Kalau harga lalu menembus P terakhir sampai menyentuh FVG, struktur baru terbentuk (swing = titik terjauh di antara kedua P) dan MSS sah kalau close menembus swing itu.
  BREAK MSS M5 DI LUAR GAP FVG (BS_M5_ABOVE_FVG=1, default mati): close M5 yang mem-break swing MSS harus di atas tepi atas gap FVG H1 (Short: di bawah tepi bawah); kalau tidak, MSS tidak valid. ENTRY DI GAP FVG (BS_M5_ENTRY_FVG=1, default mati): limit di tepi atas gap FVG (Short: tepi bawah), bukan di swing.
  MSS M5 DARI PERTAMA KALI MASUK ZONA (BS_ZONE_FIRST=1; default mati, default = struktur dicari saat FVG tersentuh): begitu harga pertama kali masuk zona, MSS langsung dicari (tetap dicari walau harga keluar zona). MSS hanya SAH kalau FVG sudah tersentuh sebelum MSS; kalau MSS keduluan = tidak valid, tunggu FVG disentuh lalu cari MSS lagi.
  PEMICU (BS_TRIGGER=fvg default): TIDAK cari low. Setelah harga masuk zona, tunggu FVG (sisa gap, di dalam zona) disentuh -> cari MSS M5 (P = low terdalam sejak masuk zona). Gagal = trade dari MSS itu kena SL -> tunggu FVG lain disentuh untuk cari MSS lagi (tiap FVG hanya dipakai sekali, tersentuh = terpakai). BS_TRIGGER=low = cara lama.
  ZONA LOW (BS_ZONE=1 default): low hanya jadi kandidat kalau berada DI BAWAH ujung bawah swing struktur terbaru (mis. MSS Long + 3 struktur bullish = swing low struktur ke-3) sampai ujung MSS. Short = cermin. Bias lama (BS_DUAL) menghitung struktur searahnya sendiri sejak bias live berganti.
  FVG (BS_FVG=1 default, Fibonacci dimatikan BS_FIB=0): cari FVG H1 dari awal MSS sampai titik tertinggi. BS_FVG_GAP=0 = FRESH: gap belum dimasuki candle mana pun sesudah 3 candle FVG. BS_FVG_GAP=1 (default) = yang MASIH ADA GAP-nya: boleh sudah terisi sebagian, zona valid = sisa gap. Low hanya jadi kandidat kalau ada FVG fresh DI BAWAH low (Short: di atas). Low tersentuh -> harus menyentuh FVG itu -> baru MSS M5 sah; MSS duluan = gugur, cari low lain.
  Env: BS_ENTRY (mss_m5|eng), BS_M5_N (1), BS_M5_SLBUF (0).

backtest_web.py -- MODE bias_sweep (NS_MODE=bias_sweep): TF struktur BS_TF (default 60 = H1), struktur hanya jadi BIAS, entry = limit setelah sweep + engulfing
  Bias (Long; Short = cermin): struktur P -> MSS seperti mode mss_flip. MSS baru mengubah bias kalau SESUDAH MSS ada minimal satu struktur searah MSS (BS_CONFIRM=1: P awal baru sesudah MSS lalu P2 menembus P awal; Long = swing high makin tinggi). Sebelum itu bias lama tetap; ujung MSS ter-break sebelum ada struktur = MSS gagal. Kalau ujung MSS di-break (wick menyentuh), bias berbalik ke arah sebelumnya
  (ujung bias baru = pergerakan terjauh sebelum break). Kalau ujung bias hasil balik itu di-break lagi, bias dikosongkan sampai ada MSS baru.
  Range = dari ujung bias sampai titik tertinggi (Long) / terendah (Short) sejak bias. Harga MENYENTUH titik tertinggi (Short: terendah) range = pencarian low direset dan dicari lagi dari candle sesudahnya (terus berulang sampai MSS lawan / bias berubah).
  Entry (bias Long): dari ujung atas range cari swing low (BS_N kiri-kanan) pertama = kandidat. Kalau ada candle CLOSE menembus level kandidat (BS_SWEEP=close; body = min(open,close)) low itu terbreak = gagal, cari low baru yang lebih bawah. Candle yang PERTAMA KALI menyentuh kandidat (wick, tanpa close menembus) = candle sweep; candle TEPAT sesudahnya HARUS engulfing
  (close di atas high candle sweep, low tidak di bawah low candle sweep) = setup. Tidak engulfing = low gagal, cari low lain yang lebih bawah. Limit di 50% body engulfing, SL di ujung wick candle sweep (BS_SL=wick, default), ujung wick candle engulfing (BS_SL=eng), atau 50% range candle sweep (BS_SL=mid), TP = titik tertinggi range. TP tersentuh sebelum limit terisi = batal.
  (limit juga dibatalkan kalau bias berubah). Satu posisi / satu limit pada satu waktu. Env: BS_TF (60), BS_N (1), MF_MIN_STRUCT, MF_EQUAL, MF_BODY, MF_SL_REV (balik bias saat ujung MSS di-break).
backtest_web.py -- STRATEGI: mss_flip (NS_MODE=mss_flip)
MODE mss_flip (M5 default, bisa MF_TF=15 dst, Long & Short, stop-and-reverse, TANPA TP). Alur (Long; Short = cermin):
  1) P awal boleh acak: swing low valid (MF_N=1 candle kiri & 1 kanan tidak melebihi; angka sama = tidak valid, MF_EQUAL=invalid). P berikutnya HANYA yang mengikuti P sebelumnya:
     swing low yang lebih rendah dari P terakhir (di-break/di-sweep) = P baru = struktur terbentuk. Swing low yang tidak lebih rendah diabaikan (bukan bagian struktur).
  2) Swing (referensi) = high tertinggi di antara P lama dan P baru, dihitung ulang tiap P baru. Minimal MF_MIN_STRUCT=1 struktur.
  3) Swing di-break = MSS: candle M5 pertama yang CLOSE di atas swing. Entry MARKET di close candle MSS. SL = ujung MSS (low terendah dari P sampai candle MSS). TANPA TP.
  4) Posisi keluar hanya lewat SL atau MSS LAWAN: begitu struktur lawan terbentuk (mis. setelah Long naik, bikin struktur naik lalu MSS Short), posisi lama ditutup
     di close candle MSS lawan (FLIP) dan langsung entry arah lawan. MSS searah saat posisi masih terbuka diabaikan. Setelah entry atau SL, kedua rantai P dimulai dari nol
     (P hanya dari candle sesudah entry/SL). R hasil = (exit - entry) / jarak SL, dikurangi fee. Posisi belum selesai di akhir data tidak dihitung.
  Env: MF_TF (5; 15 = M15), MF_N (1), MF_EQUAL (invalid|valid), MF_MIN_STRUCT (1), MF_FLIP (1; 0 = MSS lawan diabaikan, keluar hanya lewat SL).
backtest_web.py -- (strategi lama) acuan_mss
BOS (env NS_BOS=1, DEFAULT di mode mss_only): setelah MSS jangan langsung entry. Tunggu BOS: SH1 (swing ref MSS) tertembus SH2, SH2 tertembus SH3 (swing low harus ada di antara
SH2-SH3). Entry MARKET di close candle konfirmasi BOS (SH3 terkonfirmasi), SL di swing low BOS (Short: swing high). Gagal kalau ujung MSS (P) tertembus sebelum BOS. NS_BOS=0 = entry langsung di MSS.
TP struct1 (env NS_TP=struct1, DEFAULT utk mode mss_only): TP di ujung swing STRUKTUR PERTAMA. Lookback dari P1 (P valid pertama): P lama yang melebihi/menyamai
P terbaru menjadi batas (bukan bagian struktur); P-1 = swing pertama sesudah batas; TP = swing low (Short) / swing high (Long) dari P-1 s/d P1. NS_TP=rr -> TP 1:RR.
STRUKTUR (env NS_MIN_STRUCT, default 2): sebelum MSS boleh terjadi, harus ada minimal 2 struktur: P1 tertembus P2 (struktur 1), lalu P2 tertembus P3
(struktur 2). Baru setelah itu MSS dicek terhadap P terakhir. Boleh 3 struktur atau lebih, asal tidak cuma satu. NS_MIN_STRUCT=0 = cara lama (tanpa syarat struktur); 1 = cukup P1 tertembus P2.
MODE fibo_bos (env NS_MODE=fibo_bos, DEFAULT; M5 saja, Long & Short). Aturan: P lama harus di-BREAK BODY (close) oleh P baru, bukan cuma di-sweep wick;
  sedangkan swing low harus di-SWEEP wick (close tidak menembusnya). FB_BREAK_BODY=0 = P lama cukup dilewati wick/high.
  1) BOS BESAR (Long; Short = cermin): P lama ditembus P baru (swing high lebih tinggi), swing low valid di antaranya = L. Setelah P baru terkonfirmasi, L di-sweep WICK
     (low <= L, body/close tidak di bawah L; close < L = batal), lalu P baru di-break (close > P baru) => BOS besar. Ujung bawah = low terendah dari sweep s/d break.
  2) Dari ujung bawah cari rantai P1,P2,P3,... (swing high makin tinggi) terus melanjutkan, sampai swing low dari P terbaru TERSENTUH (setelah BOS besar terbentuk).
     Kalau ujung bawah diambil (low < ujung bawah) sebelum itu => batal.
  3) Fibonacci: 0% = ujung atas (high tertinggi sejak ujung bawah sampai sebelum sentuh), 100% = ujung bawah. Saat swing low tersentuh: LIMIT entry 75% (FB_ENTRY_DEPTH),
     SL 100%, TP -15% (FB_TP_EXT, di atas 0%). Limit dipasang setelah candle sentuh close; batal kalau TP tercapai sebelum terfill. FB_PAIR_MAX = jarak maks 2 P berurutan.
MODE (env NS_MODE):
  mss_only         : murni M5, tanpa level H1. Cari MSS (per arah, berurutan; MSS berikutnya dicari mulai candle MSS sebelumnya). MSS terbentuk ->
                     langsung entry MARKET di close candle MSS, SL ujung MSS (P), TP 1:RR (NS_ENTRY/NS_TP diabaikan). MSS_WINDOW = jendela pencarian (candle).
  touch (DEFAULT)  : level awal H1 langsung jadi ACUAN. Level tersentuh di M5 (Long: low <= level, Short: high >= level) -> langsung cari MSS M5
                     -> entry MARKET di close candle MSS, SL ujung MSS, TP 1:RR. Tanpa break-out.
  breakout_acuan   : level tertembus body H1 (break-out) -> MSS pertama (ujungnya jadi acuan) -> acuan tersentuh -> MSS kedua -> entry.
ENTRY (env NS_ENTRY):
  bo_bi (DEFAULT)  : setelah MSS jangan langsung entry. Tunggu ujung MSS (P) BREAK-OUT (body/close M5 menembus keluar), lalu BREAK-IN (close M5 kembali
                     ke dalam ujung itu). Entry MARKET di close candle break-in. SL = pergerakan terjauh di luar MSS dari break-out s/d break-in
                     (Long: low terendah, Short: high tertinggi). Kadaluarsa NS_EXPIRE_MIN (60) menit sejak break-out kalau tidak break-in.
                     TP (NS_TP=far, DEFAULT) = pergerakan terjauh dari MSS sebelum ujung MSS break-out (Long: high tertinggi dari candle MSS s/d candle break-out,
                     Short: low terendah). NS_TP=rr -> TP fix 1:RR. RR hasil jadi bervariasi per trade (ditampilkan 'RR target').
  mss              : entry MARKET langsung di close candle MSS, SL di ujung MSS.
Keterangan alur di bawah menjelaskan mode breakout_acuan; mode touch memakai langkah 1 lalu loncat ke langkah 4 (sentuh level) dan 5-6.

ALUR (Long; Short = cermin)
1) LEVEL AWAL H1 (tanpa FVG, tanpa EMA): c1 bearish lalu c2 bullish, level = ujung wick terendah c1/c2.
   (Short: c1 bullish lalu c2 bearish, level = ujung wick tertinggi c1/c2.)
   FILTER LEVEL (NS_LV_N=5): candle pemilik ujung wick terpanjang (c1 atau c2) harus punya 5 candle kiri dan 5 candle kanan
   yang tidak melebihi ujung itu (body/wick; Support: tidak ada low lebih rendah, Resisten: tidak ada high lebih tinggi).
   Angka sama persis dianggap tidak melebihi (NS_LV_EQUAL=valid; invalid = ditolak). NS_LV_N=0 = filter mati.
   Level baru dianggap ada setelah 5 candle kanan close, jadi break-out dicari mulai candle setelahnya.
2) BREAK-OUT: candle H1 pertama setelah c2 yang BODY-nya close menembus level (Long: close < level; Short: close > level).
   Sentuhan wick saja tidak dihitung.
3) MSS PERTAMA: begitu candle break-out close, langsung cari MSS M5 (aturan P valid + swing referensi, N kiri-kanan = NS_P_SWING / NS_MSS_SWING).
   MSS pertama TIDAK entry. Ujung MSS (P = low terendah utk Long, high tertinggi utk Short) dijadikan ACUAN.
4) ACUAN TERSENTUH: candle M5 pertama setelah MSS pertama yang menyentuh acuan (Long: low <= acuan, Short: high >= acuan).
5) MSS KEDUA: dari candle sentuh, cari MSS M5 lagi. Sekarang boleh ENTRY: MARKET di close candle MSS kedua.
6) SL = ujung MSS kedua (P kedua), tanpa buffer. TP = RR x jarak entry-SL (default 1:3). Tanpa batas waktu.
   Dalam 1 candle M5 SL dicek duluan. Posisi yang belum selesai di akhir data tidak dihitung.
Aturan lain: sinyal kembar (arah + candle MSS sama) dihitung sekali; sinyal dilewati kalau posisi searah di koin yang sama masih terbuka.
Risk RISK_PCT dari balance (compounding, 1 akun bersama semua koin), fee masuk FEE_ENTRY_PCT + keluar FEE_EXIT_PCT.

Deploy Railway: Start command -> python backtest_web.py ; buka domain Railway.
Endpoint: /  (dashboard) | /struktur.txt (download; struktur H1 tanpa trade: struktur, mss_long/mss_short, pembalikan arah; ?coin=XXX) | /trades.txt (DOWNLOAD; satu blok per trade, satu field per baris; ?view=1 = lihat di browser) | /ringkasan.txt (download; ?view=1) | /logs
Env: SYMBOLS (mis. FARTCOINUSDT,ETHFIUSDT), BACKTEST_START_DATE, BACKTEST_END_DATE, RR (3), RISK_PCT, INITIAL_BALANCE,
FEE_ENTRY_PCT, FEE_EXIT_PCT, LEVERAGE, MARGIN_USAGE_CAP, MAX_CONCURRENT (kosong/0 = tanpa batas),
NS_MODE (fibo_bos|touch|breakout_acuan|mss_only), FB_ENTRY_DEPTH (0.786), FB_TP_MODE (body|ext), FB_P_MODE (pairs|chain), FB_BREAK_BODY (1), FB_SW_EQUAL (valid|merge|invalid), FB_TRACK_MAX, FB_TRACK_CAP, FB_TP_EXT (0.15), FB_PAIR_MAX (500), NS_MIN_STRUCT (2), NS_BOS (1; hanya mss_only), NS_TP (far|rr|struct1), NS_STRUCT_LOOKBACK (1000), ONE_POS_PER_DIR (1; 0 = boleh banyak posisi searah), MSS_WINDOW (3000), NS_ENTRY (bo_bi|mss), NS_TP (far|rr), NS_EXPIRE_MIN (60), NS_LV_N (5), NS_LV_EQUAL (valid), NS_P_SWING (1), NS_MSS_SWING (1), NS_LOOKBACK (100), NS_P_EQUAL / NS_SW_EQUAL (merge), NS_MSS_REF (range).
"""
import os, threading, time, bisect, heapq, glob, re
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

import numpy as np
import pandas as pd
try:
    from pybit.unified_trading import HTTP
except Exception:      # pybit tidak terpasang -> fetch akan gagal dgn pesan jelas
    HTTP = None

# ============================================================
# CONFIG
# ============================================================
PORT             = int(os.environ.get('PORT', 8080))
INITIAL_BALANCE  = float(os.environ.get('INITIAL_BALANCE', '100.0'))
RISK_PCT         = float(os.environ.get('RISK_PCT', '0.01'))
FEE_ENTRY_PCT    = float(os.environ.get('FEE_ENTRY_PCT', '0.0006'))
FEE_EXIT_PCT     = float(os.environ.get('FEE_EXIT_PCT', str(0.0006 * 3)))
RR               = float(os.environ.get('RR', '5'))
LEVERAGE         = float(os.environ.get('LEVERAGE', '50'))
MARGIN_USAGE_CAP = float(os.environ.get('MARGIN_USAGE_CAP', '0.90'))
_mc = os.environ.get('MAX_CONCURRENT', '').strip().lower()
MAX_CONCURRENT   = float('inf') if _mc in ('', '0', 'unlimited', 'inf') else int(_mc)

NS_MSS_SWING = int(os.environ.get('NS_MSS_SWING', 1))      # swing fractal M5: N candle kiri & kanan
NS_P_SWING   = int(os.environ.get('NS_P_SWING', 1))        # P valid M5: N candle kiri & kanan tidak melampaui P
NS_LOOKBACK  = int(os.environ.get('NS_LOOKBACK', 100))     # swing boleh dari N candle M5 sebelum candle awal pencarian MSS
NS_SW_EQUAL  = os.environ.get('NS_SW_EQUAL', 'merge').strip().lower()
NS_P_EQUAL   = os.environ.get('NS_P_EQUAL', 'merge').strip().lower()
NS_MSS_REF   = os.environ.get('NS_MSS_REF', 'fractal').strip().lower()
NS_MODE      = os.environ.get('NS_MODE', 'fvg_sr').strip().lower()      # touch (default) = level tersentuh M5 -> MSS | breakout_acuan = break-out -> MSS1 jadi acuan -> MSS2
NS_ENTRY     = os.environ.get('NS_ENTRY', 'bo_bi').strip().lower()     # bo_bi (default) = tunggu ujung MSS break-out lalu break-in, entry market di break-in | mss = entry market langsung di close MSS
NS_TP        = os.environ.get('NS_TP', 'far').strip().lower()          # far (default) = TP di pergerakan terjauh dari MSS sebelum ujung MSS break-out | rr = TP fix 1:RR
NS_EXPIRE_MIN = int(os.environ.get('NS_EXPIRE_MIN', 60))             # kadaluarsa (menit) sejak break-out ujung MSS kalau belum break-in
SEPARATE_COINS  = os.environ.get('SEPARATE_COINS', '0').strip() not in ('0', 'false', 'no')   # 0 (default) = satu akun gabungan semua koin, compounding | 1 = terpisah per koin
ONE_POS_PER_DIR = os.environ.get('ONE_POS_PER_DIR', '0' if NS_MODE in ('range_h1', 'fvg_sr') else '1').strip() not in ('0', 'false', 'no')   # 1 posisi per arah per koin (sinyal searah dilewati selama posisi terbuka)

# ---- RANGE CANDLE H1 (NS_MODE=range_h1, DEFAULT) ----
RH_SL_BUF         = float(os.environ.get('RH_SL_BUFFER_PCT', '0.005'))     # SL = ujung wick candle sweep +/- buffer ini (0.005 = 0.5%) ke arah menjauh dari entry
RH_SL_CAP_RANGE   = os.environ.get('RH_SL_CAP_RANGE', '0') == '1'          # 1 = SL tidak boleh melewati ujung range M (dipasang tepat di ujung range kalau hitungan melewati) | 0 (default) = tanpa batas
RH_TWO_WAY        = os.environ.get('RH_TWO_WAY', '1') == '1'               # 1 (default) = setelah satu sisi inside di-sweep, sisi lawan tetap diamati (long dan short dari range yang sama) | 0 = berhenti setelah sweep pertama
RH_ENTRY_AT       = os.environ.get('RH_ENTRY_AT', 'inside')                # inside (default) = limit di ujung wick candle inside sisi yang di-sweep | sweep = limit di ujung wick candle sweep
RH_SL_BASIS       = os.environ.get('RH_SL_BASIS', 'sweep')                 # sweep (default) = SL dari ujung wick candle sweep | entry = SL dari harga entry
RH_INSIDE_STRICT  = os.environ.get('RH_INSIDE_STRICT', '1') == '1'         # 1 (default) = inside harus benar-benar di dalam: high < high M dan low > low M (harga sama bukan inside) | 0 = boleh sama
RH_BREAK_MODE     = os.environ.get('RH_BREAK_MODE', 'side')                # side (default) = close di luar inside hanya mematikan sisi itu, sisi lawan tetap diamati | cancel = pengamatan range berhenti
RH_M_NOT_INSIDE   = os.environ.get('RH_M_NOT_INSIDE', '0') == '1'          # 1 = candle range M sendiri tidak boleh inside candle sebelumnya
RH_ORDER_TTL_H    = int(os.environ.get('RH_ORDER_TTL_H', '0'))             # kadaluarsa limit (jam), 0 = menunggu tanpa batas (batal kalau level TP tersentuh dulu)
RH_EXIT_MODE      = os.environ.get('RH_EXIT_MODE', 'range_tp')             # range_tp (DEFAULT) = tanpa TP awal; saat range baru terbentuk (candle inside baru close) setelah limit terisi, TP dipasang di wick inside baru (Long: wick atas inside, Short: wick bawah inside), exit di TP atau SL | tp = TP di ujung wick lawan candle range (versi lama) | range = tanpa TP, posisi ditutup di close candle inside range baru
RH_EXIT_TP_UPDATE = os.environ.get('RH_EXIT_TP_UPDATE', '1') == '1'        # (RH_EXIT_MODE=range_tp) 1 (default) = TP dipindah ke wick inside terbaru setiap ada range baru | 0 = TP dipasang sekali di range baru pertama
RH_FVG_AFTER      = os.environ.get('RH_FVG_AFTER', '1') == '1'             # (fvg) 1 (default) = 1 candle SETELAH candle break boleh jadi candle ketiga FVG (limit dipasang setelah candle itu close) | 0 = FVG hanya sampai candle break
RH_M5_MSS         = os.environ.get('RH_M5_MSS', '1') == '1'                # (fvg) 1 (default) = TIDAK langsung limit: saat wick atas FVG H1 (Short: wick bawah) tersentuh, cari MSS di M5 (P ditembus P lalu swing di-break), entry limit di P yang ditembus P terakhir, SL ujung bawah candle pertama FVG M5 | 0 = limit langsung di FVG H1
RH_M5_BODY        = os.environ.get('RH_M5_BODY', 'body')                   # body (default) = P dan swing M5 pakai BODY saja (min/max open-close), tanpa wick | close = pakai close saja (line chart). Break swing selalu pakai close
RH_M5_ENTRY       = os.environ.get('RH_M5_ENTRY', 'swing')                 # swing (default) = limit di swing yang di-break untuk MSS | pold = limit di P lama (yang ditembus P terakhir) | fvg = limit di wick atas (Short: wick bawah) candle pertama FVG M5 pada MSS (FVG M5 wajib ada) | market = entry MARKET di open candle M5 sesudah candle break MSS (langsung terisi)
RH_M5_TOUCH       = os.environ.get('RH_M5_TOUCH', 'body')                  # body (default) = M5 harus menyentuh wick FVG H1 dengan BODY (Long: body low <= level; Short: body high >= level), sweep wick saja tidak cukup | wick = wick cukup
RH_M5_P_EQ        = os.environ.get('RH_M5_P_EQ', '1') == '1'               # 1 (default) = P baru dengan angka SAMA dengan P lama juga jadi struktur (swing diambil di antara keduanya) | 0 = harus lebih rendah (Short: lebih tinggi)
RH_M5_SL          = os.environ.get('RH_M5_SL', 'mss')                      # mss (default) = SL di ujung MSS (Long: low wick terendah dari P baru sampai candle break; Short: high tertinggi) | fvg = SL di ujung wick candle pertama FVG M5
RH_M5_SL_END      = os.environ.get('RH_M5_SL_END', 'wick')                 # (RH_M5_SL=mss) wick (default) = SL di ujung wick terekstrem MSS | body = SL di ujung BODY terekstrem MSS (Long: dasar body terendah dari P baru sampai candle break; Short: puncak body tertinggi)
RH_M5_NEED_FVG    = os.environ.get('RH_M5_NEED_FVG', '0') == '1'           # 1 = MSS tanpa FVG M5 tidak entry (pada RH_M5_SL=mss) | 0 (default) = FVG M5 tidak dicari. Pada RH_M5_SL=fvg FVG selalu wajib
RH_M5_ONCE        = os.environ.get('RH_M5_ONCE', 'next')                   # 1 MSS hanya untuk 1 trade (setup paling awal yang ambil). next (default) = setup lain yang bertemu MSS terpakai lanjut cari MSS berikutnya | drop = setup itu dibuang | off = boleh dipakai ulang
RH_M5_HIGH_CANCEL = os.environ.get('RH_M5_HIGH_CANCEL', '1') == '1'                 # 1 (default) = setelah pemicu tersentuh, kalau harga mencapai titik tertinggi (Short: terendah) sejak candle break sampai saat pemicu tersentuh -> setup gugur (juga membatalkan limit yang belum terisi) | 0 = tidak
RH_M5_ARM         = os.environ.get('RH_M5_ARM', 'gap')                     # gap (default) = pengawasan titik tertinggi mulai saat GAP FVG H1 tersentuh (wick atau body M5, sisi terdekat dari arah harga), sebelum pemicu entry tersentuh | trigger = mulai saat pemicu (wick candle pertama FVG) tersentuh BODY
RH_M5_FVG_AFTER   = os.environ.get('RH_M5_FVG_AFTER', '1') == '1'          # 1 (default) = 1 candle M5 setelah candle break MSS boleh jadi candle ketiga FVG M5
RH_M5_INVALID     = os.environ.get('RH_M5_INVALID', '0') == '1'            # 0 (default) = cari MSS terus, tidak gugur walau harga menembus batas bawah H1 | 1 = pencarian MSS gugur kalau harga menembus SL H1 sebelum MSS valid
RH_STRATEGY       = os.environ.get('RH_STRATEGY', 'fvg')                    # fib (DEFAULT) = break candle range -> limit di kedalaman Fibonacci candle range | body = limit di ujung body candle range | fvg = limit di candle pertama FVG | sweep = metode lama (sweep inside)
RH_FIB_LEVEL      = float(os.environ.get('RH_FIB_LEVEL', '0.618'))         # (fib) break atas: high M = 0%, low M = 100%, entry di kedalaman ini (Long); break bawah: low M = 0%, high M = 100% (Short)
RH_BREAK_WITH_BODY = os.environ.get('RH_BREAK_WITH_BODY', '1') == '1'            # 1 (default) = break harus searah warna candle range M: bullish (close > open) hanya break atas (Long), bearish (close < open) hanya break bawah (Short); break salah arah atau M doji = range gugur | 0 = bebas
RH_NO_SWEEP       = os.environ.get('RH_NO_SWEEP', '1') == '1'              # 1 (default) = range harus langsung break tanpa sweep: M bullish -> wick atas range tidak boleh disapu (wick lewat tapi close di dalam) sebelum break atas; M bearish -> wick bawah tidak boleh disapu sebelum break bawah. Kena sweep = range gugur | 0 = sweep diabaikan
RH_MIN_CANDLES_BEFORE_BREAK = int(os.environ.get('RH_MIN_CANDLES_BEFORE_BREAK', '1'))   # minimal candle sesudah candle range yang tidak boleh break (2 = candle ke-3 dst baru boleh break; break lebih awal = range dibuang)
RH_TP_MODE        = os.environ.get('RH_TP_MODE', 'swing')                  # swing (DEFAULT) = TP di swing H1 terakhir sebelum limit tersentuh (fractal 1 kiri 1 kanan; Long swing high, Short swing low) | extreme = pergerakan terjauh sejak break sampai limit terisi
RH_SWING_LOOKBACK = int(os.environ.get('RH_SWING_LOOKBACK', '1000'))       # batas pencarian swing ke belakang (candle H1)
RH_BODY_SL_BUF    = float(os.environ.get('RH_BODY_SL_BUFFER_PCT', '0.002'))   # (fib/body) SL = ujung wick candle range sisi seberang +/- buffer ini (0.002 = 0.2%)
RH_FVG_PICK       = os.environ.get('RH_FVG_PICK', 'all')                   # (fvg) all (default) = SEMUA FVG jadi pemicu M5 (berurutan: FVG berikutnya baru ditunggu setelah entry sebelumnya kena SL; FVG yang sudah tersentuh saat MSS dianggap terpakai; 1 MSS = 1 entry) | first = hanya FVG paling awal | last = hanya paling akhir
RH_FVG_SL_BUF     = float(os.environ.get('RH_FVG_SL_BUFFER_PCT', '0'))     # (fvg) buffer SL di luar ujung wick candle pertama FVG
RH_CANCEL_ON_RANGE = os.environ.get('RH_CANCEL_ON_RANGE', '0') == '1'      # 1 = limit yang belum terisi dibatalkan kalau range baru (candle inside baru) terbentuk lebih dulu
RH_M5_MSS = RH_M5_MSS and RH_STRATEGY in ('fvg', 'fib', 'body') and NS_MODE == 'range_h1'      # level pemicu H1: fvg = wick atas candle pertama FVG H1 | fib = kedalaman Fibonacci RH_FIB_LEVEL (61.8%) | body = ujung body candle range
RH_NOTP           = (NS_MODE == 'range_h1' and RH_STRATEGY == 'sweep' and RH_EXIT_MODE != 'tp')
RH_WAIT_MAX_H     = int(os.environ.get('RH_WAIT_MAX_H', '0'))              # batas tunggu sweep setelah candle inside (jam), 0 = tanpa batas (berakhir kalau wick melewati ujung range)
MSS_WINDOW   = int(os.environ.get('MSS_WINDOW', 3000))            # mode mss_only: jendela pencarian MSS (candle M5) per percobaan
NS_MIN_STRUCT = int(os.environ.get('NS_MIN_STRUCT', 2))              # minimal jumlah struktur sebelum MSS boleh (P1 tertembus P2 = 1, P2 tertembus P3 = 2). 0 = cara lama (MSS boleh tanpa struktur), 1 = cukup P1 tertembus P2
NS_STRUCT_LOOKBACK = int(os.environ.get('NS_STRUCT_LOOKBACK', 1000))   # NS_TP=struct1: lookback (candle M5) ke belakang dari P1 utk mencari awal struktur pertama
NS_BOS       = os.environ.get('NS_BOS', '1').strip() not in ('0', 'false', 'no')   # mode mss_only: setelah MSS tunggu BOS (SH1->SH2->SH3), entry market di konfirmasi BOS, SL swing low BOS
FB_ENTRY_DEPTH = float(os.environ.get('FB_ENTRY_DEPTH', '0.786'))       # mode fibo_bos: limit entry di kedalaman 78.6% (0% = ujung atas BOS besar, 100% = ujung bawah)
FB_TP_MODE   = os.environ.get('FB_TP_MODE', 'body').strip().lower()     # body (default) = TP di ujung BODY atas BOS besar | ext = TP di -FB_TP_EXT% di atas 0%
FB_TP_EXT    = float(os.environ.get('FB_TP_EXT', '0.15'))               # (FB_TP_MODE=ext) TP di -15% (15% dari range, DI ATAS ujung atas / 0%)
FB_P_MODE    = os.environ.get('FB_P_MODE', 'pairs').strip().lower()     # pairs (default) = tiap 2 P berurutan yang naik jadi pasangan | chain = hanya rantai P yang terus naik
FB_SW_EQUAL  = os.environ.get('FB_SW_EQUAL', 'valid').strip().lower()   # P/swing low: valid = ujung yang tidak DILEBIHI kiri-kanan (angka sama boleh) | merge/invalid = strikt
FB_BREAK_BODY = os.environ.get('FB_BREAK_BODY', '1').strip() not in ('0', 'false', 'no')   # P lama harus di-BREAK BODY (close) oleh P baru, bukan cuma wick/sweep. Swing low tetap harus di-sweep wick
FB_TRACK_MAX = int(os.environ.get('FB_TRACK_MAX', 1500))                # mode pairs: umur maks sebuah pasangan (candle M5)
FB_TRACK_CAP = int(os.environ.get('FB_TRACK_CAP', 40))                  # mode pairs: jumlah maks pasangan aktif paralel
FB_PAIR_MAX  = int(os.environ.get('FB_PAIR_MAX', 500))                  # jarak maks (candle M5) antar 2 P berurutan utk dianggap satu struktur
MF_N         = int(os.environ.get('MF_N', 1))                    # mss_flip: P valid = N candle kiri & N kanan tidak melebihi
MF_EQUAL     = os.environ.get('MF_EQUAL', 'invalid').strip().lower()   # invalid = angka sama dgn tetangga bukan P | valid = sama boleh
MF_MIN_STRUCT = int(os.environ.get('MF_MIN_STRUCT', 1))             # minimal struktur (P tertembus P baru) sebelum MSS boleh
BS_ZONE_FIRST = os.environ.get('BS_ZONE_FIRST', '0') == '1'                   # pemicu fvg: 0 (default) = struktur M5 dicari SAAT FVG TERSENTUH: tunggu FVG (di dalam zona) disentuh, P pertama = titik itu (candle sentuh / titik terdalam sejak masuk zona), P tersebut harus ditembus P baru (struktur), swing di antara kedua P, MSS sah kalau swing ditembus. 1 = begitu PERTAMA KALI masuk zona langsung cari MSS M5 (tetap dicari walau harga keluar zona); MSS baru SAH kalau FVG sudah tersentuh sebelumnya (MSS yang keduluan = tidak valid, rantai P dilanjutkan; BS_M5_KEEP_CHAIN, BS_M5_FROM_ZONE hanya berlaku di mode ini)
BS_M5_STRICT_SW = os.environ.get('BS_M5_STRICT_SW', '1') == '1'            # mss_m5: 1 (default) = seperti H1: MSS sah hanya setelah minimal BS_M5_MINSTRUCT struktur (P baru yang menembus P sebelumnya), dan swing yang dibreak = swing DI ANTARA P sebelumnya dan P terakhir (struktur terakhir). Kalau di antaranya tidak ada swing valid, MSS belum bisa (tidak memakai swing lama / swing sesudah P). 0 = cara lama
BS_M5_MINSTRUCT = int(os.environ.get('BS_M5_MINSTRUCT', 1))             # mss_m5: minimal struktur sebelum MSS sah (dipakai jika BS_M5_STRICT_SW=1)
BS_OC_SEED    = os.environ.get('BS_OC_SEED', '1') == '1'                   # BS_DUAL: rantai P bias lama MELANJUTKAN rantai terakhirnya saat bias berganti (struktur baru harus melewati P terakhirnya). 0 = rantai bias lama dimulai dari nol (bisa membuat struktur 'sendiri')
BS_ZONE_REQ   = os.environ.get('BS_ZONE_REQ', '1') == '1'                    # BS_CONFIRM=0 (MSS H1 langsung ganti bias): 1 (default) = entry baru boleh setelah struktur pertama di arah bias baru terbentuk (zona = swing struktur itu); 0 = entry boleh walau belum ada struktur (tanpa batas zona)
BS_TXT_NP     = int(os.environ.get('BS_TXT_NP', 6))                       # TXT trade: berapa P terakhir (rantai struktur H1) yang ditampilkan di bagian Bias H1
BS_PMFAIL_KEEP = os.environ.get('BS_PMFAIL_KEEP', '1') == '1'              # strict: saat MSS yang menunggu struktur GAGAL (ujung MSS ter-break), rantai P bias TIDAK dihapus: P terakhir dipertahankan, jadi low/high baru yang melewatinya langsung dihitung struktur (mis. P 0.03965 lalu low 0.0385 = struktur). 0 = cara lama (kedua rantai dihapus, P dimulai dari nol)
BS_STRUCT_HIGHER = os.environ.get('BS_STRUCT_HIGHER', '1') == '1'          # struktur H1 bias_sweep: P baru HARUS LEBIH TINGGI dari wick P sebelumnya (Short: lebih rendah) -> P high ditembus P lebih high. 0 = cara lama (P baru cukup menyentuh BODY P sebelumnya, MF_BODY)
MF_BODY      = os.environ.get('MF_BODY', '1').strip() not in ('0', 'false', 'no')   # P2,P3,... (bukan P awal): P baru harus menyentuh ujung BODY P sebelumnya (bukan wick). 0 = wick
MF_SL_REV    = os.environ.get('MF_SL_REV', '1').strip() not in ('0', 'false', 'no')   # posisi hasil MSS kena SL (= ujung MSS ter-break) -> entry lawan arah di level itu, SL di pergerakan terjauh sebelum break
MF_TF        = int(os.environ.get('MF_TF', 5))                   # timeframe mss_flip dalam menit: 5 (default) atau kelipatan 5 (mis. 15), diresample dari data M5
BS_TF        = int(os.environ.get('BS_TF', 60))                  # bias_sweep: timeframe (menit) diresample dari M5; 60 = H1
BS_SL        = os.environ.get('BS_SL', 'wick').strip().lower()    # bias_sweep: eng = SL di ujung wick candle ENGULFING (Long: low, Short: high) | wick = ujung wick candle sweep | mid = 50% range candle sweep
BS_ENTRY     = os.environ.get('BS_ENTRY', 'mss_m5').strip().lower()   # mss_m5 (default) = low H1 tersentuh -> cari MSS di M5 -> entry market | eng = cara lama (sweep + candle engulfing, limit 50% body)
BS_M5_ABOVE_FVG = os.environ.get('BS_M5_ABOVE_FVG', '0') == '1'            # mss_m5: 1 = close M5 yang mem-break swing MSS HARUS di atas tepi atas gap FVG H1 (Short: di bawah tepi bawah gap). Break di dalam gap / di bawahnya = MSS tidak valid (gugur, tunggu FVG berikutnya disentuh). 0 (default) = cara lama
BS_M5_ENTRY_FVG = os.environ.get('BS_M5_ENTRY_FVG', '0') == '1'            # mss_m5: 1 = entry limit di tepi gap FVG H1 (Long: gap atas, Short: gap bawah) bukan di swing yang di-break. 0 (default) = limit di swing
BS_M5_P_AT_TOUCH = os.environ.get('BS_M5_P_AT_TOUCH', '0') == '1'          # hanya jika BS_ZONE_FIRST=0 (tracker baru mulai saat FVG tersentuh): 1 = P pertama = candle FVG tersentuh (P itu harus ditembus P baru = struktur ke-1); 0 = P awal = titik terdalam sejak masuk zona
BS_M5_FROM_ZONE = os.environ.get('BS_M5_FROM_ZONE', '1') == '1'            # pemicu fvg: 1 (default) = pencarian struktur M5 SELALU dimulai sejak masuk zona. Kalau tracker baru harus dibuat saat FVG tersentuh (mis. setelah trade/percobaan sebelumnya selesai), candle M5 dibaca ulang dari masuk zona sampai FVG tersentuh (P, struktur, swing dibangun ulang). 0 = tracker baru mulai dari candle FVG tersentuh
BS_FVG_TO_SWING = os.environ.get('BS_FVG_TO_SWING', '1') == '1'            # pemicu fvg: 1 (default) = FVG dicari dari ujung MSS sampai SWING struktur terakhir (batas zona), bukan sampai titik tertinggi. 'FVG terakhir' = FVG paling akhir di rentang itu yang MASIH VALID (belum tertutup) saat daftar dibangun (biasanya FVG yang disentuh swing struktur terakhir). Perlu BS_ZONE=1. 0 = sampai titik tertinggi
_skl_ = os.environ.get('BS_FVG_SKIP_LAST')                                # pemicu fvg: 'always' (default) = FVG TERAKHIR (yang masih valid di rentang ujung MSS -> swing struktur terakhir) SELALU diabaikan, sweep atau bukan; FVG kedua dari akhir atau lainnya tetap dipakai. 'sweep' = hanya diabaikan kalau struktur terakhir cuma sweep (wick menembus P sebelumnya, tidak ada close H1 yang menembus). 'off' = semua FVG dipakai
if _skl_ is None:                                                           # kompatibel dengan BS_FVG_SKIP_SWEEP lama (1 = sweep, 0 = off)
    _sw_ = os.environ.get('BS_FVG_SKIP_SWEEP')
    _skl_ = 'always' if _sw_ is None else ('sweep' if _sw_ == '1' else 'off')
BS_FVG_SKIP_LAST = _skl_.lower()
BS_FVG_SKIP_SWEEP = BS_FVG_SKIP_LAST != 'off'                               # dipakai kode: ada aturan abaikan FVG terakhir
BS_M5_KEEP_CHAIN = os.environ.get('BS_M5_KEEP_CHAIN', '1') == '1'          # pemicu fvg (tracker sejak masuk zona): 1 (default) = MSS yang keduluan sebelum FVG tersentuh TIDAK membuang tracker: swing itu dianggap terpakai, P terakhir dipertahankan, rantai P M5 dilanjutkan. Kalau harga lalu menembus P terakhir (mis. P 0.115 -> P 0.110 menyentuh FVG), struktur baru terbentuk dengan swing = titik terjauh di antara kedua P, dan MSS sah kalau close menembus swing itu. 0 = tracker dibuang (gugur), tunggu FVG disentuh lalu mulai dari nol
BS_M5_ENTRY  = os.environ.get('BS_M5_ENTRY', 'limit_sw').strip().lower()   # mss_m5: limit_sw (default) = limit di swing yang di-break | market = market di close MSS
BS_MINI      = os.environ.get('BS_MINI', '0') == '1'                       # H1: 1 = mode mini-struktur (default MATI): struktur = P ditembus P (kiri-kanan 1) yang WAJIB punya minimal 1 MINI-STRUKTUR di dalamnya (dari ujung swing struktur sampai tertingginya; mini-struktur = P ditembus P kiri-kanan 1, swing bebas). Struktur tanpa mini-struktur / tanpa pullback yang menembus swing mini-struktur terakhir struktur sebelumnya = hanya mini-struktur untuk struktur sebelumnya (digabung). Zona entry = dari ujung swing struktur sampai swing mini-struktur terakhir; FVG dicari di zona itu. MSS H1 = close menembus swing STRUKTUR terakhir, bias langsung ganti (tanpa konfirmasi), satu bias (BS_DUAL=0). 0 = cara lama
BS_DUAL      = os.environ.get('BS_DUAL', '1') == '1'                       # bias DUA ARAH: bias Long dan Short sama-sama hidup. Bias live (terbaru, dari MSS+struktur H1) menentukan MSS H1; bias lama (arah lawan) TETAP cari low/high -> MSS M5 -> entry, TP di titik tertinggi (Long) / terendah (Short) range-nya sendiri. 0 = cara lama (hanya 1 bias, bias lama dibuang saat bias berganti)
BS_DUAL_PM   = os.environ.get('BS_DUAL_PM', '1') == '1'                    # BS_DUAL=1: 1 (default) = TIDAK ada blokir: walau MSS lawan sudah terjadi (menunggu struktur konfirmasi) pencarian entry bias live TETAP jalan (mode dua bias); 0 = bias live diblok saat MSS lawan menunggu seperti cara lama
BS_M5_ENDBREAK = os.environ.get('BS_M5_ENDBREAK', '0') == '1'            # mss_m5: 1 = ujung bias tersentuh mengakhiri/membalik bias (cara lama); 0 (default) = TIDAK. Bias hanya selesai kalau titik tertinggi range tercapai atau H1 MSS+struktur melawan bias
BS_ZONE_SWEEP2 = os.environ.get('BS_ZONE_SWEEP2', '0') == '1'               # zona/rentang FVG: 1 = kalau struktur H1 TERAKHIR hanya sweep wick (P baru menembus P sebelumnya cuma lewat wick, belum ada close H1 yang menembus), zona + rentang FVG berhenti di swing struktur KEDUA terakhir (bukan swing struktur terakhir). Begitu ada close H1 yang menembus P sebelumnya, zona kembali ke swing struktur terakhir. 0 (default) = cara lama
BS_M5_SWFRAC = os.environ.get('BS_M5_SWFRAC', '0') == '1'                # mss_m5: 0 (default) = swing bebas: titik terjauh di antara P sebelumnya dan P terakhir (Long: high tertinggi; Short: low terendah), TANPA syarat kiri-kanan; 1 = swing MSS wajib kiri-kanan N (fractal); 0 = swing bebas = high tertinggi (Short: low terendah) antara P lama dan P baru. Aturan P (kiri-kanan N) tetap.
BS_M5_SLMODE = os.environ.get('BS_M5_SLMODE', 'end').strip().lower()   # mss_m5: end (default) = SL di ujung MSS | low_mss = SL di low M5 (kiri 1 kanan 1) terdekat ke belakang dari candle break, kalau tidak ada = ujung MSS
BS_TRIGGER   = os.environ.get('BS_TRIGGER', 'fvg')                         # mss_m5: pemicu pencarian MSS M5. 'fvg' (default) = TIDAK cari low: setelah harga masuk zona, tunggu FVG (yang masih ada gap-nya, di dalam zona) disentuh -> cari MSS M5; kalau gagal (trade dari MSS itu kena SL) tunggu FVG lain. 'low' = cara lama (cari low H1 kandidat -> tersentuh -> FVG -> MSS)
BS_ZONE      = os.environ.get('BS_ZONE', '1') == '1'                       # mss_m5: low (Long) HANYA jadi kandidat kalau berada DI BAWAH ujung bawah swing struktur terbaru (struktur searah bias yang terakhir), sampai ujung MSS. Short = cermin (high di atas ujung atas swing struktur terbaru, sampai ujung MSS). 0 = semua low di bawah titik tertinggi
BS_FVG_GAP   = os.environ.get('BS_FVG_GAP', '1') == '1'                   # FVG: 0 = FVG FRESH (gap belum dimasuki candle mana pun sesudah 3 candle FVG); 1 (default) = FVG yang MASIH ADA GAP-nya (boleh sudah terisi sebagian; zona valid = sisa gap yang belum tersentuh, selama belum tertutup penuh). 0 = FVG fresh (gap belum dimasuki sama sekali)
BS_FVG       = os.environ.get('BS_FVG', '1') == '1'                       # mss_m5: FVG fresh (H1) dari awal MSS sampai titik tertinggi. Low kandidat hanya dipakai kalau ada FVG fresh DI BAWAH-nya (Short: di atas). Setelah low tersentuh, harga harus menyentuh FVG itu dulu, baru MSS M5 sah. MSS duluan = gugur, cari low lain
BS_FIB       = os.environ.get('BS_FIB', '0') == '1'                       # mss_m5: Fibonacci pada struktur H1. 100% = ujung bawah struktur H1 terbaru (P baru menembus P lama; Short: ujung atas), 0% = titik tertinggi (Short: terendah). Low hanya dicari di kedalaman >= BS_FIB_DEPTH
BS_FIB_DEPTH = float(os.environ.get('BS_FIB_DEPTH', 0.618))                 # kedalaman minimum low (0.5 = 50% range)
BS_WARMUP    = int(os.environ.get('BS_WARMUP', 100))                      # mss_m5: N candle H1 pertama tiap koin TIDAK boleh ada trade (data awal, pergerakan kecil). Struktur/bias tetap dihitung; low yang tersentuh saat warm-up dianggap terpakai
BS_M5_N      = int(os.environ.get('BS_M5_N', 1))                   # mss_m5: P dan swing M5 = N candle kiri & N kanan
BS_M5_MSS2   = os.environ.get('BS_M5_MSS2', '0') == '1'                 # mss_m5: 1 (default) = setelah MSS-1 JANGAN entry; tunggu ujung MSS tersentuh lalu cari MSS-2 (swing = high tertinggi dari awal break MSS-1 s/d ujung tersentuh; kalau bikin struktur bearish lagi, swing dihitung ulang) | 0 = entry setelah MSS-1
BS_M5_SLREF  = os.environ.get('BS_M5_SLREF', 'wick').strip().lower()      # mss_m5 (SLMODE=end): wick (default) = SL di ujung wick MSS | body = di ujung BODY candle ujung MSS (Long: min(open,close) candle low terendah; Short: max)
BS_M5_MINRR  = float(os.environ.get('BS_M5_MINRR', 0))                     # mss_m5: RR rencana minimum (entry limit, SL, TP). Di bawah ini TIDAK trade (limit tidak dipasang). 0 = tanpa filter
BS_M5_SLBUF  = float(os.environ.get('BS_M5_SLBUF', 0))             # mss_m5: buffer SL di luar ujung MSS (dalam % harga, 0 = tepat di ujung)
BS_SWEEP     = os.environ.get('BS_SWEEP', 'close').strip().lower()  # bias_sweep: low dianggap TERBREAK (bukan sweep) kalau close candle menembus levelnya (close) | atau body menembus (body)
_bt_ = os.environ.get('BS_TRACE', '').strip()
_BS_TRACE = tuple(int(x) for x in _bt_.split(',')) if _bt_ else None   # debug saja
_BS_LOG = []
_STRUCT_EV = {}
BS_CONFIRM   = int(os.environ.get('BS_CONFIRM', 1))               # bias_sweep: bias baru baru berlaku setelah MSS DIIKUTI minimal N struktur searah MSS (P2 menembus P awal sesudah MSS). 0 = bias langsung berubah saat MSS
BS_STRICT    = os.environ.get('BS_STRICT', '1') == '1'                  # mss_m5: 1 (default) = rantai H1 satu arah: bias Long hanya cari P high (struktur bullish) -> MSS hanya short; bias Short hanya P low -> MSS hanya long. Rantai lawan baru jalan setelah MSS, hanya untuk konfirmasi struktur. 0 = dua rantai selalu jalan (lama)
BS_N         = int(os.environ.get('BS_N', 1))                    # bias_sweep: swing N kiri & N kanan (rantai P dan pencarian low/high entry)
MF_FLIP      = os.environ.get('MF_FLIP', '1').strip() not in ('0', 'false', 'no')   # MSS lawan menutup posisi & entry arah lawan
NS_LV_N      = int(os.environ.get('NS_LV_N', 5))                  # filter level: ujung wick terpanjang c1/c2 -> N candle kiri & kanan tidak melebihi (0 = matikan)
NS_LV_EQUAL  = os.environ.get('NS_LV_EQUAL', 'valid').strip().lower()  # valid = angka sama TIDAK dianggap melebihi | invalid = angka sama ditolak

if NS_MODE == 'mss_only':          # murni M5: MSS terbentuk -> entry market di close MSS, SL ujung MSS, TP 1:RR (tanpa level/break-out/break-in)
    NS_ENTRY = 'mss'; NS_TP = 'rr' if NS_TP == 'rr' else 'struct1'      # default mss_only: TP di ujung swing struktur pertama (NS_TP=rr -> TP 1:RR)

BACKTEST_START_DATE = os.environ.get('BACKTEST_START_DATE', '2025-01-01')
BACKTEST_END_DATE   = os.environ.get('BACKTEST_END_DATE', datetime.now(timezone.utc).strftime('%Y-%m-%d'))
CACHE_DIR = os.environ.get('CACHE_DIR', './data_cache')
os.makedirs(CACHE_DIR, exist_ok=True)

SYMBOLS = [
    'PENDLEUSDT', 'PYTHUSDT', 'BLURUSDT', '1000BONKUSDT', 'WUSDT',
    'USUALUSDT', 'ETHFIUSDT', 'LABUSDT', 'IOTAUSDT', '1000FLOKIUSDT',
    'HBARUSDT', 'PLUMEUSDT', 'BERAUSDT', 'MASKUSDT', 'ESPORTSUSDT',
    'IMXUSDT', 'CRVUSDT', 'ACHUSDT', 'FARTCOINUSDT', 'AEVOUSDT',
    'ICPUSDT', 'ENAUSDT', 'ADAUSDT', 'WIFUSDT', 'DYDXUSDT',
    'BATUSDT', 'LRCUSDT', 'IOUSDT', 'BOMEUSDT', 'OPUSDT',
    'POPCATUSDT', 'WOOUSDT', 'STORJUSDT', 'ROSEUSDT', 'POWRUSDT',
    'JUPUSDT', 'HUSDT', 'STRKUSDT', 'IOTXUSDT', 'MEWUSDT',
    'VIRTUALUSDT', 'POLUSDT', 'CKBUSDT', 'ASTRUSDT'
]
DATA_DIRS = [d for d in (os.environ.get('DATA_DIR', '').strip(), './data', '.') if d]


def _find_txt(symbol):
    for d in DATA_DIRS:
        fl = sorted(glob.glob(os.path.join(d, f"{symbol}_5m*.txt")))
        if fl:
            return fl[-1]
    return None


def _parse_bybit_txt(path):
    rows = []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            if '|' not in line:
                continue
            a, b = line.split('|', 1)
            try:
                dt = datetime.strptime(a.strip(), '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
                p = b.split()
                rows.append({'ts': int(dt.timestamp() * 1000), 'open': float(p[0]), 'high': float(p[1]), 'low': float(p[2]), 'close': float(p[3]), 'vol': float(p[4]) if len(p) > 4 else 0.0})
            except (ValueError, IndexError):
                continue
    return pd.DataFrame(rows).drop_duplicates(subset='ts').sort_values('ts').reset_index(drop=True) if rows else pd.DataFrame()


if os.environ.get('SYMBOLS', '').strip():
    SYMBOLS = [x.strip().upper() for x in os.environ['SYMBOLS'].split(',') if x.strip()]
else:
    _found = sorted({m.group(1) for d in DATA_DIRS for fn in glob.glob(os.path.join(d, '*_5m*.txt')) for m in [re.match(r'^([A-Z0-9]+)_5m', os.path.basename(fn))] if m})
    if _found:
        SYMBOLS = _found          # ada file TXT Bybit -> uji koin-koin itu saja

H1_MS = 3600 * 1000
M5_MS = 5 * 60 * 1000


def _date_to_ms(date_str):
    dt = datetime.strptime(date_str, '%Y-%m-%d').replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)

_START_MS = _date_to_ms(BACKTEST_START_DATE)
_END_MS   = _date_to_ms(BACKTEST_END_DATE) + 86400 * 1000 - 1

# ============================================================
# GLOBAL STATE
# ============================================================
_lock = threading.Lock()
_log = []
_phase = 'running'
_trades = []
_summary = {}
_funnel = {}
_monthly = []
_avg_monthly_growth = 0.0
_per_symbol = []
_coin_res = []


def _entry_desc():
    if NS_MODE == 'fvg_sr' and SR_CONF_MODE == 'pullback':
        return f'H4 pullback EMA20 searah EMA50/200, volatilitas tinggi, SL {PB_ATR:g} x ATR14, TP 1:{RR:g}'
    if NS_MODE == 'fvg_sr' and SR_CONF_MODE == 'momentum':
        return f'H2 momentum {MO_N // 12} hari, entry 09:00 WIB, SL {MO_ATR:g} x ATR14, TP 1:{RR:g}'
    if NS_MODE == 'fvg_sr' and SR_CONF_MODE in ('breakout', 'sweep', 'momentum', 'pullback'):
        if SR_CONF_MODE == 'sweep' and SW_ENTRY in ('sr', 'close_sr'):
            return ('H1 sweep high/low kemarin -> ' + ('entry di close sweep' if SW_ENTRY == 'close_sr' else 'limit di resistance/support terdekat')) + f', SL wick 2 candle itu + {SW_BUF*100:g}%, TP 1:{RR:g}'
        return (('H1 sweep high/low kemarin (sesi 15:00-07:00 WIB)' + (' lalu 1 candle lawan arah' if SW_PULL else ' + engulfing 1 candle sebelumnya' if SW_ENGULF else '')) if SR_CONF_MODE == 'sweep' else f'H1 close menembus high/low {BO_N} candle') + f' -> entry market, SL {BO_ATR:g} x ATR14, TP 1:{RR:g}'
    if NS_MODE == 'fvg_sr':
        return ('FVG H1 -> resistance (bullish) / support (bearish) di dalam gap -> ' + (('searah EMA200 -> FVG M5 memantul -> entry MELAWAN arah FVG, ' if SR_CONF_MODE == 'riset' else 'level dijebol body lalu disentuh 2x -> entry terbalik, ' if SR_CONF_MODE == 'balik' else 'entry di close candle pertama di luar level, ' if SR_CONF_MODE == 'direct' else 'candle sentuh melawan arah + candle searah close di luar level -> limit, ' if SR_CONF_MODE == 'reversal' else 'tunggu sentuh + engulfing H1 -> limit, ') if SR_CONFIRM else 'limit di level, ')
                + ('TP titik terjauh sejak FVG' if SR_TP == 'ext' else f'TP 1:{RR:g}'))
    if NS_MODE == 'smc_simple':
        return ('gap FVG H1 tersentuh -> struktur + MSS di M5 -> entry MARKET di close candle MSS, SL ujung MSS' + (f' +{SMC_SL_BUF*100:g}%' if SMC_SL_BUF else '')
                + ', TP titik tertinggi (Short: terendah) sejak ujung swing struktur H1')
    if NS_MODE == 'range_h1' and RH_STRATEGY != 'sweep':
        _en = {'fib': f"limit di kedalaman Fibonacci {RH_FIB_LEVEL*100:g}% candle range (break atas: high M = 0%, low M = 100%; break bawah: low M = 0%, high M = 100%), SL ujung wick candle range sisi seberang +/- {RH_BODY_SL_BUF*100:g}%",
               'body': f"limit di ujung body candle range (break bawah: body atas; break atas: body bawah), SL ujung wick candle range +/- {RH_BODY_SL_BUF*100:g}%",
               'fvg': f"limit di ujung wick candle pertama FVG searah break (dari candle inside sampai candle break, +1 candle sesudah break boleh jadi candle ketiga FVG; tanpa FVG = tidak entry), SL ujung wick sebaliknya candle pertama FVG"}.get(RH_STRATEGY, '')
        _tp = ('TP di swing H1 terakhir sebelum limit tersentuh (fractal 1 kiri 1 kanan; Long swing high, Short swing low)' if RH_TP_MODE == 'swing' else 'TP di pergerakan terjauh sejak break sampai limit terisi')
        return (f"break = close di luar wick candle range M (sweep tidak menggagalkan; minimal {RH_MIN_CANDLES_BEFORE_BREAK} candle sesudah range tidak boleh break); {_en}; {_tp}"
                + ('; limit batal kalau range baru terbentuk dulu' if RH_CANCEL_ON_RANGE else ''))
    if NS_MODE == 'range_h1':
        return (f"candle range M -> candle inside R (high R {'<' if RH_INSIDE_STRICT else '<='} high M, low R {'>' if RH_INSIDE_STRICT else '>='} low M); sweep sisi R (wick lewat, close kembali di dalam R, tidak melewati ujung range M) = bias "
                f"({'dua arah' if RH_TWO_WAY else 'satu arah'}); limit di ujung wick {'inside R' if RH_ENTRY_AT == 'inside' else 'candle sweep'}, SL ujung wick sweep +{RH_SL_BUF*100:g}%"
                f"{' (dibatasi ujung range)' if RH_SL_CAP_RANGE else ''}, " + ({'tp': 'TP ujung wick lawan candle range M', 'range_tp': 'tanpa TP awal: saat range baru terbentuk TP dipasang di wick inside baru (Long: wick atas, Short: wick bawah)' + (', dipindah tiap range baru' if RH_EXIT_TP_UPDATE else ', sekali di range baru pertama'), 'range': 'tanpa TP: ditutup di close candle inside range baru'}.get(RH_EXIT_MODE, '')))
    if NS_MODE == 'bias_sweep' and BS_ENTRY == 'mss_m5':
        return "bias H1 dari struktur/MSS; low H1 tersentuh -> cari MSS di M5 (swing 1 kiri-1 kanan antara ujung bawah M5 s/d candle sentuh; kalau P bawah ditembus P baru, swing dihitung ulang) -> " + ("entry market di close MSS" if BS_M5_ENTRY == 'market' else "entry LIMIT di swing yang di-break (batal kalau TP tersentuh dulu)") + ", SL ujung MSS, TP titik tertinggi/terendah range"
    if NS_MODE == 'bias_sweep':
        return f"bias dari struktur/MSS → limit 50% body engulfing setelah sweep low/high, SL {'di ujung wick candle engulfing' if BS_SL == 'eng' else 'di ujung wick candle sweep' if BS_SL == 'wick' else '50% range candle sweep'}, TP titik tertinggi/terendah range"
    if NS_MODE == 'mss_flip':
        return 'MSS (swing antara P lama-P baru di-break close) → entry market di close MSS, SL ujung MSS, TANPA TP; keluar hanya lewat SL atau MSS lawan (flip)'
    if NS_MODE == 'fibo_bos':
        return (f'Fibonacci dari ujung atas (0%) ke ujung bawah (100%) BOS besar; swing low P tersentuh → limit entry {FB_ENTRY_DEPTH*100:.1f}%, '
                f'SL 100%, ' + ('TP di ujung body atas BOS besar' if FB_TP_MODE == 'body' else f'TP -{FB_TP_EXT*100:.0f}% (di atas 0%)'))
    if NS_ENTRY == 'bo_bi':
        tp = 'TP = pergerakan terjauh dari MSS sebelum ujungnya break-out' if NS_TP == 'far' else f'TP 1:{RR:g}'
        return (f"ujung MSS break-out lalu break-in (maks {NS_EXPIRE_MIN} menit) → entry market di break-in, "
                f"SL pergerakan terjauh di luar MSS, {tp}")
    if NS_MODE == 'mss_only' and NS_BOS:
        return 'MSS → tunggu BOS (SH1→SH2→SH3) → entry market di konfirmasi BOS, SL swing low BOS, ' + ('TP di ujung swing struktur pertama (P-1 s/d P1)' if NS_TP == 'struct1' else f'TP 1:{RR:g}')
    return f"entry market di close MSS, SL ujung MSS, " + ('TP di ujung swing struktur pertama (P-1 s/d P1)' if NS_TP == 'struct1' else f'TP 1:{RR:g}')


def _ts():
    return (datetime.now(timezone.utc) + timedelta(hours=7)).strftime('%H:%M:%S')

def _wib(ts_ms):
    if ts_ms is None:
        return ''
    dt = datetime.fromtimestamp(int(ts_ms) / 1000, tz=timezone.utc) + timedelta(hours=7)
    return dt.strftime('%Y-%m-%d %H:%M')

def _log_msg(msg):
    line = f"[{_ts()}] {msg}"
    print(line, flush=True)
    with _lock:
        _log.append(line)

# ============================================================
# FETCH DATA M5 DARI BYBIT (dgn cache). H1 dibentuk dari M5 (12 candle/jam, hanya jam lengkap).
# ============================================================
def _cache_path(symbol, tf):
    return os.path.join(CACHE_DIR, f"{symbol}_{tf}_{BACKTEST_START_DATE}_{BACKTEST_END_DATE}.csv")

def _load_cache(symbol, tf):
    path = _cache_path(symbol, tf)
    if os.path.exists(path):
        try:
            df = pd.read_csv(path)
            if not df.empty and {'ts', 'open', 'high', 'low', 'close', 'vol'}.issubset(df.columns):
                return df
        except Exception as e:
            _log_msg(f"   ⚠ {symbol} {tf}: cache korup ({e}), fetch ulang dari Bybit.")
    return None

def _save_cache(symbol, tf, df):
    try:
        df.to_csv(_cache_path(symbol, tf), index=False)
    except Exception as e:
        _log_msg(f"   ⚠ {symbol} {tf}: gagal simpan cache — {e}")

def fetch_bybit_m5(symbol):
    _tp = _find_txt(symbol)
    if _tp:
        df = _parse_bybit_txt(_tp)
        df = df[(df['ts'] >= _START_MS) & (df['ts'] <= _END_MS)].reset_index(drop=True) if len(df) else df
        _log_msg(f"   📄 {symbol} M5: baca file TXT {os.path.basename(_tp)} ({len(df):,} candle) — skip fetch Bybit.")
        return df
    cached = _load_cache(symbol, 'M5')
    if cached is not None:
        _log_msg(f"   💾 {symbol} M5: pakai cache ({len(cached):,} candle) — skip fetch Bybit.")
        return cached
    if HTTP is None:
        raise RuntimeError("pybit belum terpasang (pip install pybit)")
    session = HTTP(testnet=False)
    rows, cur_end = [], _END_MS
    while True:
        for attempt in range(4):
            try:
                res = session.get_kline(symbol=symbol, category='linear', interval=5,
                                        limit=1000, start=_START_MS, end=cur_end)
                data = res['result']['list']
                break
            except Exception as e:
                wait = 2 ** attempt
                _log_msg(f"   ⚠ {symbol} M5 API error (attempt {attempt+1}): {e} — retry {wait}s")
                time.sleep(wait)
        else:
            _log_msg(f"   ❌ {symbol} M5: gagal fetch setelah 4 percobaan.")
            break
        if not data:
            break
        for kl in data:
            rows.append({'ts': int(kl[0]), 'open': float(kl[1]), 'high': float(kl[2]),
                         'low': float(kl[3]), 'close': float(kl[4]), 'vol': float(kl[5])})
        oldest_ts = int(data[-1][0])
        if oldest_ts <= _START_MS:
            break
        cur_end = oldest_ts - 1
        time.sleep(0.15)
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows).drop_duplicates(subset='ts').sort_values('ts').reset_index(drop=True)
    _save_cache(symbol, 'M5', df)
    return df


def build_h1(m5df):
    d = m5df[['ts', 'open', 'high', 'low', 'close']].copy()
    d['hh'] = (d['ts'] // H1_MS) * H1_MS
    g = d.groupby('hh')
    h1 = pd.DataFrame({'ts': g['hh'].first(), 'open': g['open'].first(), 'high': g['high'].max(),
                       'low': g['low'].min(), 'close': g['close'].last(), 'n': g.size()})
    return h1[h1['n'] == 12].drop(columns='n').reset_index(drop=True)

# ============================================================
# MSS M5 (P valid + swing referensi) -- sama dgn versi backtest_web.py sebelumnya
# ============================================================
def _ns_fractals(arr, lo, hi, N, sup, mode):
    """Swing fractal pada arr[lo:hi] (Long: high, Short: low), N candle kiri & kanan harus STRIKT kurang ekstrem.
    mode 'merge': candle berurutan dgn angka sama = SATU KESATUAN (kesatuan valid kalau N candle sebelum dan N candle sesudah kesatuan
      strikt tidak melebihi/sama). mode 'invalid': angka sama dgn tetangga = bukan swing. mode 'valid': sama boleh (cara lama).
    Return (list idx candle TERAKHIR tiap swing (menentukan kapan swing terkonfirmasi), dict {idx terakhir: idx candle PERTAMA kesatuan})."""
    m = hi - lo
    if m < 2 * N + 1:
        return [], {}
    seg = arr[lo:hi]
    if mode == 'valid':
        w = np.lib.stride_tricks.sliding_window_view(seg, 2 * N + 1)
        c_ = w[:, N]
        m_ = (c_ >= w.max(axis=1)) if sup else (c_ <= w.min(axis=1))
        ids = (np.flatnonzero(m_) + lo + N).tolist()
        return ids, {i: i for i in ids}
    chg = np.flatnonzero(seg[1:] != seg[:-1]) + 1
    starts = np.concatenate(([0], chg)); ends = np.concatenate((chg - 1, [m - 1]))
    if mode != 'merge':
        keep = ends == starts
        starts, ends = starts[keep], ends[keep]
    ok = (starts - N >= 0) & (ends + N < m)
    starts, ends = starts[ok], ends[ok]
    v = seg[starts]
    good = np.ones(len(v), dtype=bool)
    for kk in range(1, N + 1):
        if sup:
            good &= (seg[starts - kk] < v) & (seg[ends + kk] < v)
        else:
            good &= (seg[starts - kk] > v) & (seg[ends + kk] > v)
    st = (starts[good] + lo).tolist(); en = (ends[good] + lo).tolist()
    return en, dict(zip(en, st))


def _ns_find_mss(sup, tj0, stop, H5, L5, C5, resume=None):
    """Market Structure Shift M5 setelah acuan tersentuh di candle tj0 (SMC).
    Long : harga turun ke acuan, low terendah = P. MSS = candle M5 pertama yang CLOSE di atas swing high referensi.
    Short: kebalikannya (P = high tertinggi, referensi = swing low).
    P VALID: candle ekstrem (Long: low terendah sejak sentuh; Short: high tertinggi) yang tidak dilampaui oleh NS_P_SWING (default 1) candle di kirinya
      dan NS_P_SWING candle di kanannya (P baru valid setelah candle kanan ke-N closed; kiri boleh candle sebelum sentuh). Angka SAMA PERSIS dgn tetangga kiri/kanan juga TIDAK valid (NS_P_EQUAL='invalid', default): P harus
      benar-benar lebih dalam dari kedua tetangganya (Long: low-nya < low kiri DAN < low kanan). P baru dianggap valid setelah candle
      kanannya closed; kalau candle kanan membuat ekstrem yang lebih jauh, kandidat lama gugur (bukan P) dan kandidat baru yang dipakai;
      kalau candle kanan sama persis, kandidat itu tidak valid sampai ada ekstrem baru yang lebih dalam.
      MSS hanya dicek terhadap P yang valid.
    Swing referensi:
     - Selama baru ada 1 P valid: swing fractal (NS_MSS_SWING kiri-kanan, default 1; angka sama dgn tetangga = BUKAN swing, NS_SW_EQUAL='invalid';
       boleh dari NS_LOOKBACK candle sebelum sentuh) terakhir sebelum P.
     - NS_MSS_REF='range' (default): swing BARU ADA kalau sebuah P valid tertembus P valid baru (ekstrem lebih jauh); P pertama saja belum punya swing (tidak ada fallback ke fractal sebelum P). Tiap P valid baru muncul, swing = swing FRACTAL (NS_MSS_SWING kiri-kanan) dengan HIGH TERTINGGI (Short: LOW TERENDAH) antara P valid lama s/d
       P valid baru (inklusif). Dihitung ulang di SETIAP pergeseran P (tidak kumulatif). Tidak ada swing fractal di range -> swing lama dipertahankan.
     - NS_MSS_REF='range_max': sama, tapi swing hanya naik (Long) / turun (Short), tidak pernah diturunkan (tertinggi sejak P pertama).
     - NS_MSS_REF='fractal' (cara lama): referensi selalu swing fractal terakhir sebelum P.
    resume=(idx candle penembus P lama, idx P lama, idx terakhir kesatuan P lama, idx swing lama): lanjutkan alur setelah MSS GAGAL (P lama tertembus ekstrem baru):
      kandidat P baru mulai dari candle penembus, swing = swing fractal tertinggi/terendah antara P lama s/d P baru, lalu tunggu MSS berikutnya.
    Return (idx candle MSS, idx P valid, idx candle swing yang ditembus, idx terakhir kesatuan P, idx P valid PERTAMA) / None."""
    N = NS_MSS_SWING
    NP = NS_P_SWING
    hi = min(stop, len(H5))
    lo = max(tj0 - NS_LOOKBACK, 0)
    arr = H5 if sup else L5
    use_range = (NS_MSS_REF != 'fractal')
    sw, sw_first = _ns_fractals(arr, lo, hi, N, sup, NS_SW_EQUAL)
    if not sw and not use_range:
        return None
    more = (lambda a, b: L5[a] < L5[b]) if sup else (lambda a, b: H5[a] > H5[b])        # a lebih ekstrem dari b
    strict = (NS_P_EQUAL != 'valid')
    if strict:      # tetangga b harus benar-benar tidak melampaui a: sama persis = tidak valid
        ok_nb = (lambda a, b: L5[b] > L5[a]) if sup else (lambda a, b: H5[b] < H5[a])
    else:           # sama dianggap boleh
        ok_nb = (lambda a, b: L5[b] >= L5[a]) if sup else (lambda a, b: H5[b] <= H5[a])
    merge = (NS_P_EQUAL == 'merge')
    ext5 = L5 if sup else H5

    def left_ok_fn(c):      # NP candle di kiri P tidak boleh melampaui P (boleh candle sebelum sentuh)
        if c - NP < 0:
            return False
        return all(ok_nb(c, c - kk) for kk in range(1, NP + 1))

    def range_swing(a, b):  # swing fractal N kiri-kanan TERTINGGI (Short: TERENDAH) yg kesatuannya ada di [a, b]; None kalau tidak ada
        best = None; bv = None
        for e in sw[bisect.bisect_left(sw, a):]:
            if e > b:
                break
            f = sw_first[e]
            if f < a:
                continue
            v = H5[f] if sup else L5[f]
            if best is None or ((v > bv) if sup else (v < bv)):
                best, bv = f, v
        return best

    cand = tj0; cand_last = tj0
    if merge:       # kesatuan angka sama: ikut melebar ke kiri (candle sebelum sentuh yg angkanya sama)
        while cand - 1 >= 0 and ext5[cand - 1] == ext5[tj0]:
            cand -= 1
    left_ok = left_ok_fn(cand); right_bad = False
    Pv = None; Pv_last = None; rref = None; P1_first = None     # P1_first = P valid PERTAMA (awal rantai struktur)
    nstruct = 0         # jumlah STRUKTUR: berapa kali P valid tertembus P valid yang lebih ekstrem (P1->P2 = 1, P2->P3 = 2). MSS baru boleh kalau nstruct >= NS_MIN_STRUCT
    t0 = tj0 + 1
    if resume is not None:     # lanjut setelah MSS gagal: P baru = ekstrem yang menembus P lama
        t_new, Pv, Pv_last, rref = resume
        nstruct = 1; P1_first = Pv
        cand = t_new; cand_last = t_new
        left_ok = left_ok_fn(cand); right_bad = False
        t0 = t_new + 1
    for t in range(t0, hi):
        if more(t, cand):                               # ekstrem baru -> kandidat lama gugur
            cand = t; cand_last = t; left_ok = left_ok_fn(cand); right_bad = False
            continue
        if merge and t == cand_last + 1 and ext5[t] == ext5[cand]:
            cand_last = t                               # angka sama menyambung -> satu kesatuan, jendela kanan dihitung ulang dari sini
            continue
        # candle t tidak melampaui cand: sisi kanan (NP candle setelah cand/kesatuan) harus semuanya tidak melampaui / sama
        if t <= cand_last + NP and not ok_nb(cand, t):
            right_bad = True                            # sama persis / melampaui di jendela kanan -> cand bukan P (sampai ada ekstrem baru)
        if Pv != cand and left_ok and not right_bad and t >= cand_last + NP:
            if use_range and Pv is not None:            # P valid baru: swing = swing fractal tertinggi/terendah antara P lama s/d P baru
                cx = range_swing(Pv_last, cand)
                if cx is not None:
                    if NS_MSS_REF == 'range_max' and rref is not None and ((H5[cx] <= H5[rref]) if sup else (L5[cx] >= L5[rref])):
                        pass            # 'range_max': swing hanya naik/turun, tidak pernah diturunkan
                    else:
                        rref = cx       # 'range': dihitung ulang di SETIAP pergeseran P valid; tidak ada swing fractal di range -> swing lama dipertahankan
            if Pv is not None:
                nstruct += 1                            # P valid lama tertembus P valid baru = 1 struktur
            if Pv is None:
                P1_first = cand
            Pv = cand; Pv_last = cand_last
        if Pv != cand:
            continue
        if nstruct < NS_MIN_STRUCT:
            continue            # struktur belum cukup (mis. min 2: P1 tertembus P2, P2 tertembus P3), belum boleh MSS
        if use_range:
            if rref is None:
                continue        # belum ada P yang tertembus P baru (atau belum ada swing di antaranya) -> belum ada swing, belum bisa MSS
            ref = rref
        else:
            k = bisect.bisect_right(sw, min(cand - 1, t - N)) - 1
            if k < 0:
                continue
            ref = sw_first[sw[k]]
        if (C5[t] > H5[ref]) if sup else (C5[t] < L5[ref]):
            return t, cand, ref, cand_last, P1_first
    return None


def _ns_find_bos(sup, tj0, q, P, ref, slv, stop, H5, L5):
    """BOS M5 setelah MSS (candle q) -- dipakai NS_ENTRY_MODE='bos_swinglow'. Long (Short = cermin):
      SH1 = swing high referensi MSS (ref). SH2 = swing high fractal (NS_MSS_SWING kiri-kanan) pertama yang terbentuk di/setelah candle MSS dan
      lebih tinggi dari SH1 (SH1 tertembus SH2). SH3 = swing high fractal berikutnya yang lebih tinggi dari SH2 (SH2 tertembus SH3).
      SWING LOW = low TERENDAH di antara SH2 dan SH3 (candle di antaranya); harus swing fractal NS_MSS_SWING kiri-kanan juga.
      Kalau SWING LOW tidak valid -> SH3 menjadi SH2 yang baru, lanjut cari SH3 berikutnya (rantai).
      BOS terbentuk saat SH3 terkonfirmasi (candle kanan ke-N closed); limit entry dipasang di harga SWING LOW setelah itu.
      GAGAL kalau sebelum BOS terbentuk P (ujung MSS) tertembus ekstrem yang lebih jauh: MSS tidak jadi konfirmasi, alur P-swing-MSS dilanjutkan (cari MSS berikutnya).
    Return ('ok', {conf, sh2, sh3, sl, entry, fi}) | ('gagal', idx candle yang menembus P) | None (belum ada BOS sampai stop)."""
    N = NS_MSS_SWING
    hi = min(stop, len(H5))
    lo = max(tj0 - NS_LOOKBACK, 0)
    ah, al = (H5, L5) if sup else (L5, H5)          # ah: sisi swing high (Short: low), al: sisi swing low (Short: high)
    hs, hf = _ns_fractals(ah, lo, hi, N, sup, NS_SW_EQUAL)
    ls, lf = _ns_fractals(al, lo, hi, N, not sup, NS_SW_EQUAL)
    beats = (lambda a, b: a > b) if sup else (lambda a, b: a < b)
    bos = None; sh2 = None
    for e in hs:
        f = hf[e]
        if f < q:
            continue
        v = float(ah[f])
        if sh2 is None:
            if beats(v, float(ah[ref])):
                sh2 = (f, e)
            continue
        if not beats(v, float(ah[sh2[0]])):
            continue
        a, b = sh2[1] + 1, f - 1
        slx = None
        if a <= b:
            m = float(al[a:b + 1].min() if sup else al[a:b + 1].max())
            for e2 in ls:
                f2 = lf[e2]
                if f2 < a:
                    continue
                if f2 > b:
                    break
                if float(al[f2]) == m:
                    slx = f2; break
        if slx is not None:
            bos = {'conf': e + N, 'sh2': sh2[0], 'sh3': f, 'sl': slx, 'entry': float(al[slx])}
            break
        sh2 = (f, e)                                # swing low tidak valid -> SH3 jadi SH2 baru
    fi = None
    if q + 1 < hi:
        seg = (L5[q + 1:hi] < L5[P]) if sup else (H5[q + 1:hi] > H5[P])        # P tertembus ekstrem baru
        if seg.any():
            fi = q + 1 + int(seg.argmax())
    if bos is not None and (fi is None or fi > bos['conf']):
        bos['fi'] = fi              # candle pertama yang menembus P setelah BOS terbentuk (None = belum pernah sampai stop)
        return 'ok', bos
    if fi is not None:
        return 'gagal', fi
    return None


# ============================================================
# DETEKSI SINYAL PER KOIN
# ============================================================
def find_exit(sup, t, sl, tp, H5, L5):
    """Return (idx candle exit, harga exit, 'SL'/'TP') atau None kalau belum selesai. SL dicek duluan."""
    n5 = len(H5); s = t + 1
    while s < n5:
        e = min(s + 4096, n5)
        if sup:
            a = np.flatnonzero(L5[s:e] <= sl); bb = np.flatnonzero(H5[s:e] >= tp)
        else:
            a = np.flatnonzero(H5[s:e] >= sl); bb = np.flatnonzero(L5[s:e] <= tp)
        ia = int(a[0]) if len(a) else None
        ib = int(bb[0]) if len(bb) else None
        if ia is not None and (ib is None or ia <= ib):
            return s + ia, sl, 'SL'
        if ib is not None:
            return s + ib, tp, 'TP'
        s = e
    return None


def _first_close(sup, C5, start, tip, outside=True):
    """Index candle M5 pertama (>= start) yang BODY (close) menembus tip ke luar: Long close < tip, Short close > tip."""
    n5 = len(C5); s = start
    while s < n5:
        seg = C5[s:s + 4096]
        w = np.flatnonzero(seg < tip) if sup else np.flatnonzero(seg > tip)
        if len(w):
            return s + int(w[0])
        s += 4096
    return None


def tp_first_structure(sup, P1, Pn, H5, L5):
    """TP di ujung swing STRUKTUR PERTAMA.
    Contoh struktur naik (P = high; entry Short): P-2 0.120, P-1 0.105, P1 0.110, P2 0.115, P3 0.120 (P3 = P terbaru/ujung MSS).
    Lookback dari P1 ke belakang: struktur yang benar-benar pertama = rantai P lama yang TIDAK melebihi (>=) P terbaru. P-2 (0.120 >= 0.120) bukan bagian
    struktur -> batas. P-1 = swing (fractal) pertama sesudah batas -> awal/ujung struktur. TP = swing low (Short) / swing high (Long) dari P-1 sampai P1.
    Kalau tidak ada swing sebelum P1 (P-1 = P1): pakai rentang dari candle sesudah batas sampai P1.
    Long (P = low, struktur turun) adalah cermin: batas = low <= P terbaru, TP = high tertinggi dari P-1 sampai P1.
    Return (tp, idx awal struktur) / (None, None) kalau tidak valid."""
    n5 = len(H5); NP = NS_P_SWING
    lo = max(0, P1 - NS_STRUCT_LOOKBACK)
    if sup:
        w = np.flatnonzero(L5[lo:P1] <= L5[Pn])
    else:
        w = np.flatnonzero(H5[lo:P1] >= H5[Pn])
    b = lo + int(w[-1]) if len(w) else lo - 1                 # candle batas (P lama yang melebihi/menyamai P terbaru); tidak ada -> awal lookback
    start = P1
    for j in range(b + 1, P1):
        if j - NP < 0 or j + NP >= n5:
            continue
        if sup:
            if L5[j] < L5[j - NP:j].min() and L5[j] < L5[j + 1:j + NP + 1].min():
                start = j; break
        else:
            if H5[j] > H5[j - NP:j].max() and H5[j] > H5[j + 1:j + NP + 1].max():
                start = j; break
    a = start if start != P1 else max(b + 1, 0)
    if a > P1:
        return None, None
    tp = float(H5[a:P1 + 1].max() if sup else L5[a:P1 + 1].min())
    return tp, a


def _first_idx(arr, start, thr, ge):
    """Index pertama >= start dengan arr >= thr (ge=True) atau arr <= thr (ge=False). None kalau tidak ada."""
    n = len(arr); s = start
    while s < n:
        seg = arr[s:s + 4096]
        w = np.flatnonzero(seg >= thr) if ge else np.flatnonzero(seg <= thr)
        if len(w):
            return s + int(w[0])
        s += 4096
    return None


class _FbChain:
    """Rantai P (swing high yang saling menembus ke atas) + swing low di antara 2 P terakhir."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.Qf = None; self.Pf = None; self.Pe = None; self.conf = None; self.Pv = None
        self.L = None; self.Li = None; self.swept = False; self.sweep_i = None; self.hist = []

    def _set(self, qf, f, e, j, h, L, Li):
        self.hist.append(f)
        self.Qf = qf; self.Pf = f; self.Pe = e; self.conf = j; self.Pv = float(h[f])
        self.L = L; self.Li = Li; self.swept = False; self.sweep_i = None

    def new_high(self, f, e, j, h, l, lowfirst, st=None, c=None):
        if self.Pf is None:
            self._set(None, f, e, j, h, None, None); return
        if not (h[f] > self.Pv):
            return                                   # swing high lebih rendah dari P terbaru: abaikan
        if FB_BREAK_BODY and c is not None and not (c[self.Pe + 1:f + 1].max() > self.Pv):
            if st is not None:
                st['fb_wickonly'] += 1
            return                                   # P lama cuma dilewati wick (sweep), belum di-break body: bukan struktur
        L = Li = None
        if f - self.Pf <= FB_PAIR_MAX:
            a, b = self.Pe + 1, f - 1
            if a <= b:
                seg = l[a:b + 1]; m = seg.min()
                for x in (a + np.flatnonzero(seg == m)).tolist():
                    if x in lowfirst:                # swing low harus fractal valid
                        L, Li = float(m), x; break
        if st is not None:
            st['fb_pair' if L is not None else 'fb_pair_noL'] += 1
        self._set(self.Pf if L is not None else None, f, e, j, h, L, Li)


def _fibo_dir(symbol, sup, sg, TS5, h, l, c, st, o=None):
    """Long pada (h, l, c) apa adanya. Short = cermin: h=-low, l=-high, c=-close, harga dikembalikan dgn sg=-1.
    P = ujung candle yang tidak dilebihi N candle kiri & kanan (FB_SW_EQUAL=valid: angka sama tidak dianggap melebihi). Tiap P = kandidat P awal.
    FASE A (BOS besar): P lama di-BREAK BODY oleh P baru (ada candle close di atas P lama; FB_BREAK_BODY=1) dengan swing low valid di antaranya = L. Setelah P baru terkonfirmasi: L di-sweep WICK (low<=L, close>=L;
      close < L = batal) lalu P baru di-break BODY (close > P baru) => BOS besar. Ujung bawah = low terendah dari sweep s/d break.
      FB_P_MODE=pairs: setiap 2 P berurutan yang naik (P lama = P tepat sebelumnya) membentuk satu pasangan, semua dilacak paralel.
      FB_P_MODE=chain: hanya rantai P yang terus naik (P lebih rendah dari P terbaru diabaikan).
    FASE B: dari ujung bawah cari rantai P1,P2,P3... (swing high makin tinggi) terus sampai swing low P terbaru tersentuh SETELAH BOS besar terbentuk.
      Ujung bawah diambil (low < ujung bawah) sebelum itu => batal. Pemicu: Fibonacci dari ujung atas (0%) ke ujung bawah (100%):
      limit entry 75%, SL 100%, TP -15% (di atas 0%). Limit dipasang setelah candle pemicu close; batal kalau TP tercapai dulu."""
    n = len(h); N = NS_P_SWING
    hs, hf = _ns_fractals(h, 0, n, N, True, FB_SW_EQUAL)
    ls, lf = _ns_fractals(l, 0, n, N, False, FB_SW_EQUAL)
    conf_h = {}
    for e in hs:
        conf_h.setdefault(e + N, []).append((hf[e], e))
    lowfirst = set(lf.values())
    pairs_mode = (FB_P_MODE == 'pairs')
    out = []
    A = _FbChain(); trk = []; lastP = None; j = 0
    while j < n:
        bos = None
        if pairs_mode:
            for (f, e) in conf_h.get(j, ()):
                if lastP is not None and h[f] > h[lastP[0]] and f - lastP[0] <= FB_PAIR_MAX and FB_BREAK_BODY and not (c[lastP[1] + 1:f + 1].max() > h[lastP[0]]):
                    st['fb_wickonly'] += 1            # P lama cuma dilewati wick (sweep), belum di-break body
                elif lastP is not None and h[f] > h[lastP[0]] and f - lastP[0] <= FB_PAIR_MAX:
                    a_, b_ = lastP[1] + 1, f - 1
                    got = False
                    if a_ <= b_:
                        seg = l[a_:b_ + 1]; m = seg.min()
                        for x in (a_ + np.flatnonzero(seg == m)).tolist():
                            if x in lowfirst:
                                trk.append([lastP[0], f, e, j, float(h[f]), float(m), x, False, None]); got = True; break
                    st['fb_pair' if got else 'fb_pair_noL'] += 1
                lastP = (f, e)
            if trk:
                alive = []
                for tk in trk:
                    if j < tk[3]:
                        alive.append(tk); continue
                    if c[j] < tk[5]:
                        st['fb_closebreak'] += 1; continue          # swing low di-BREAK body: batal
                    if l[j] <= tk[5] and not tk[7]:
                        tk[7] = True; tk[8] = j; st['fb_sweep'] += 1  # swing low di-sweep wick
                    if c[j] > tk[4]:
                        if tk[7]:
                            if bos is None:
                                bos = tk
                        else:
                            st['fb_nosweep'] += 1                     # P ditembus tanpa sweep: pasangan ini tidak jadi BOS besar
                        continue
                    if j - tk[3] > FB_TRACK_MAX:
                        continue
                    alive.append(tk)
                trk = alive[-FB_TRACK_CAP:]
            if bos is None:
                j += 1; continue
            qf, pf, pv, Lsw, sw_i, Lsw_i = bos[0], bos[1], bos[4], bos[5], bos[8], bos[6]
        else:
            for (f, e) in conf_h.get(j, ()):
                A.new_high(f, e, j, h, l, lowfirst, st, c)
            if A.Pf is None or j < A.conf:
                j += 1; continue
            if A.L is not None:
                if c[j] < A.L:
                    st['fb_closebreak'] += 1; A.reset(); j += 1; continue
                if l[j] <= A.L and not A.swept:
                    A.swept = True; A.sweep_i = j; st['fb_sweep'] += 1
            if c[j] > A.Pv:
                if A.swept and A.L is not None:
                    qf, pf, pv, Lsw, sw_i, Lsw_i = A.Qf, A.Pf, A.Pv, A.L, A.sweep_i, A.Li
                else:
                    if A.L is not None:
                        st['fb_nosweep'] += 1
                    A.L = None; j += 1; continue
            else:
                j += 1; continue
        # ---- BOS besar terbentuk di candle j ----
        st['fb_bos'] += 1
        j0 = j
        b = sw_i + int(np.argmin(l[sw_i:j0 + 1])); bottom = float(l[b])
        B = _FbChain(); trig = None; jj = b + 1
        while jj < n:
            if l[jj] < bottom:
                break                                 # ujung bawah (100%) diambil sebelum pemicu
            for (f, e) in conf_h.get(jj, ()):
                if f > b:
                    B.new_high(f, e, jj, h, l, lowfirst, None, c)
            if B.Pf is not None and B.L is not None and jj >= B.conf and l[jj] <= B.L:
                if jj > j0:
                    trig = jj; break
                B.L = None                            # swing low sudah tersentuh sebelum BOS besar terbentuk: tidak berlaku
            jj += 1
        A.reset(); trk = []; lastP = None
        if trig is None:
            if jj < n:
                st['fb_invalid'] += 1
            j = jj + 1; continue
        jt = trig; st['fb_trigger'] += 1
        ti = b + int(np.argmax(h[b:jt])); top = float(h[ti]); R = top - bottom
        Ltr, Lti = B.L, B.Li
        j = jt + 1
        if R <= 0:
            continue
        entry_t = bottom + (1.0 - FB_ENTRY_DEPTH) * R
        tp_ts_ = None
        if FB_TP_MODE == 'body':
            bt_ = np.maximum(o[b:jt], c[b:jt]); kb = int(np.argmax(bt_))     # ujung BODY atas (max open/close) di BOS besar
            tp_t = float(bt_[kb]); tp_ts_ = int(TS5[b + kb])
        else:
            tp_t = top + FB_TP_EXT * R
        if tp_t <= entry_t:
            st['tp_invalid'] += 1; continue
        fi = _first_idx(l, jt + 1, entry_t, False)    # fill: low <= limit
        tpi = _first_idx(h, jt + 1, tp_t, True)       # TP tercapai
        if fi is None:
            st['fb_nofill'] += 1; continue
        if tpi is not None and tpi < fi:
            st['fb_cancel'] += 1; continue
        brk_ts_ = brk_cl_ = None
        if qf is not None:
            wk = np.flatnonzero(c[qf + 1:pf + 1] > h[qf])
            if len(wk):
                brk_ts_ = int(TS5[qf + 1 + int(wk[0])]); brk_cl_ = sg * float(c[qf + 1 + int(wk[0])])
        entry = sg * entry_t; sl = sg * bottom; tp = sg * tp_t
        dist = abs(entry - sl)
        if dist <= 0:
            continue
        cd = dict(symbol=symbol, sup=sup, d='Long' if sup else 'Short', mode='fibo_bos', lvl=0.0, formed=None, bo=None, mss1=None, acuan=None,
                  touch=None, mss=None, bo_m5=None, bi_m5=None, ptime=None, entry=entry, sl=sl, tp=tp, rr=abs(tp - entry) / dist, dist=dist,
                  t=fi, entry_ts=int(TS5[fi]),
                  fb=dict(p_old=(int(TS5[qf]) if qf is not None else None), p_new=int(TS5[pf]), p_new_px=sg * pv, L_sweep=sg * Lsw,
                          sweep_ts=int(TS5[sw_i]), bos_ts=int(TS5[j0]), bottom_ts=int(TS5[b]), bottom_px=sg * bottom, top_ts=int(TS5[ti]),
                          top_px=sg * top, L_trig=sg * Ltr, L_trig_ts=int(TS5[Lti]), trig_ts=int(TS5[jt]), fill_ts=int(TS5[fi]),
                          p_old_px=(sg * float(h[qf]) if qf is not None else None), L_sw_ts=(int(TS5[Lsw_i]) if Lsw_i is not None else None),
                          sweep_px=sg * float(l[sw_i]), sweep_close=sg * float(c[sw_i]), bos_close=sg * float(c[j0]),
                          chain=[(int(TS5[x]), sg * float(h[x])) for x in B.hist], trig_px=sg * float(l[jt]),
                          tp_ts=tp_ts_, range=abs(top - bottom), brk_ts=brk_ts_, brk_close=brk_cl_))
        if l[fi] <= bottom:                           # candle fill juga menembus SL: dianggap langsung SL
            cd['ex_override'] = (fi, sl, 'SL')
        out.append(cd)
        st['signal'] += 1
    return out


def fibo_signals(symbol, TS5, H5, L5, C5, st, O5=None):
    O5 = C5 if O5 is None else O5
    return (_fibo_dir(symbol, True, 1.0, TS5, H5, L5, C5, st, O5) +
            _fibo_dir(symbol, False, -1.0, TS5, -L5, -H5, -C5, st, -O5))


# ============================================================
# MODE mss_flip: struktur P -> MSS -> entry market, SL ujung MSS, tanpa TP, balik arah saat MSS lawan
# ============================================================
def _mf_swing_at(arr, j, N, sup, lo):
    """Swing valid di candle j. sup=True: swing LOW (low lebih rendah dari N kiri & N kanan); sup=False: swing HIGH.
    MF_EQUAL=invalid: angka sama dgn tetangga = bukan swing. Candle kiri paling jauh (j-N) tidak boleh sebelum indeks lo (awal rantai)."""
    if j - N < lo or j + N >= len(arr):
        return False
    v = arr[j]
    for k in range(1, N + 1):
        a = arr[j - k]; b = arr[j + k]
        if sup:
            if (a <= v or b <= v) if MF_EQUAL == 'invalid' else (a < v or b < v):
                return False
        else:
            if (a >= v or b >= v) if MF_EQUAL == 'invalid' else (a > v or b > v):
                return False
    return True


def mssflip_signals(symbol, TS5, H5, L5, C5, st, O5):
    """Rantai P per arah. sup=True: rantai swing LOW makin rendah -> MSS Long (close di atas swing high di antara P lama & P baru).
    sup=False: rantai swing HIGH makin tinggi -> MSS Short. Sekali entry / SL: kedua rantai direset (P hanya dari candle sesudahnya)."""
    n = len(C5); N = MF_N
    for k in ('mf_rev', 'mf_p', 'mf_struct', 'mf_mss', 'mf_flip', 'mf_sl', 'mf_same', 'mf_nodist'):
        st.setdefault(k, 0)
    new_chain = lambda reset: dict(reset=reset, p=None, first=None, prev=None, ns=0, sw=None, sw_px=None)
    ch = {True: new_chain(0), False: new_chain(0)}
    pos = None; out = []

    def close_pos(t, px, why):
        gr = ((px - pos['entry']) if pos['sup'] else (pos['entry'] - px)) / pos['dist']
        out.append(dict(symbol=symbol, sup=pos['sup'], d='Long' if pos['sup'] else 'Short', mode='mss_flip', entry=pos['entry'], sl=pos['sl'], tp=None,
                        dist=pos['dist'], rr=gr, gross_r=gr, why=why, t=pos['t'], entry_ts=int(TS5[pos['t']]), exit_ts=int(TS5[t]), exit_px=float(px), exit_idx=t,
                        **pos['info']))

    for t in range(n):
        if pos is not None and t > pos['t']:                      # SL dicek duluan (sebelum MSS di close candle yang sama)
            hit = (L5[t] <= pos['sl']) if pos['sup'] else (H5[t] >= pos['sl'])
            if hit:
                prev = pos; sl_px = prev['sl']
                close_pos(t, sl_px, 'SL'); pos = None; st['mf_sl'] += 1
                ch = {True: new_chain(t), False: new_chain(t)}
                if MF_SL_REV and prev['kind'] == 'mss':
                    # ujung MSS ter-break (SL) -> entry lawan arah di level ujung MSS. SL = pergerakan terjauh (Long gagal -> high tertinggi, Short gagal -> low terendah)
                    # dari P (ujung MSS) sampai candle SEBELUM candle break
                    seg = H5[prev['p_idx']:t] if prev['sup'] else L5[prev['p_idx']:t]
                    k_ = int(np.argmax(seg) if prev['sup'] else np.argmin(seg)); ext = float(seg[k_])
                    dist_r = (ext - sl_px) if prev['sup'] else (sl_px - ext)
                    if dist_r > 0:
                        pos = dict(sup=not prev['sup'], t=t, entry=float(sl_px), sl=ext, dist=dist_r, kind='rev', p_idx=prev['p_idx'],
                                   info=dict(kind='rev', brk_level=float(sl_px), ext_ts=int(TS5[prev['p_idx'] + k_]), ext_px=ext, from_ts=int(TS5[prev['t']])))
                        st['signal'] += 1; st['mf_rev'] += 1
        sigs = []
        for sup in (True, False):
            c = ch[sup]; arr = L5 if sup else H5; j = t - N
            if j >= 0 and _mf_swing_at(arr, j, N, sup, c['reset']):
                st['mf_p'] += 1
                if c['p'] is None:
                    c['p'] = j; c['first'] = j                                   # P awal (acak, asal N kiri & N kanan)
                elif (lambda a_, body_: (arr[j] <= (min(O5[a_], C5[a_]) if body_ else arr[a_])) if sup else (arr[j] >= (max(O5[a_], C5[a_]) if body_ else arr[a_])))(c['p'], MF_BODY and c['p'] != c['first']):
                    # struktur: P baru menyentuh P lama. P awal -> ujung wick; P2,P3,... -> ujung BODY P sebelumnya (MF_BODY=1)
                    a = c['p']
                    c['touch_px'] = float((min(O5[a], C5[a]) if sup else max(O5[a], C5[a])) if (MF_BODY and a != c['first']) else arr[a])
                    c['touch_kind'] = 'body' if (MF_BODY and a != c['first']) else 'wick'
                    seg_arr = H5 if sup else L5
                    lo_, hi_ = (a + 1, j) if j - a > 1 else (a, j + 1)
                    seg = seg_arr[lo_:hi_]
                    k_ = int(np.argmax(seg) if sup else np.argmin(seg))
                    c['sw'] = lo_ + k_; c['sw_px'] = float(seg[k_])
                    c['prev'] = a; c['p'] = j; c['ns'] += 1; st['mf_struct'] += 1
                # selain itu: swing tidak mengikuti P sebelumnya -> diabaikan
            if c['sw'] is not None and c['ns'] >= MF_MIN_STRUCT and ((C5[t] > c['sw_px']) if sup else (C5[t] < c['sw_px'])):
                sigs.append(sup)
        for sup in sigs:
            c = ch[sup]
            sl = float(L5[c['p']:t + 1].min()) if sup else float(H5[c['p']:t + 1].max())      # ujung MSS
            entry = float(C5[t]); dist = (entry - sl) if sup else (sl - entry)
            info = dict(p_first_ts=int(TS5[c['first']]), p_prev_ts=int(TS5[c['prev']]), p_ts=int(TS5[c['p']]), p_px=float(L5[c['p']] if sup else H5[c['p']]),
                        sw_ts=int(TS5[c['sw']]), sw_px=c['sw_px'], ns=c['ns'], mss_ts=int(TS5[t]), touch_px=c.get('touch_px'), touch_kind=c.get('touch_kind'))
            st['mf_mss'] += 1
            if pos is not None and pos['sup'] == sup:                          # MSS searah saat posisi terbuka: diabaikan
                st['mf_same'] += 1; ch[sup] = new_chain(t); continue
            if dist <= 0:
                st['mf_nodist'] += 1; ch[sup] = new_chain(t); continue
            if pos is not None:                                                # MSS lawan = flip
                if not MF_FLIP:
                    ch[sup] = new_chain(t); continue
                close_pos(t, entry, 'FLIP'); st['mf_flip'] += 1
            info['kind'] = 'mss'
            pos = dict(sup=sup, t=t, entry=entry, sl=sl, dist=dist, kind='mss', p_idx=c['p'], info=info)
            st['signal'] += 1
            ch = {True: new_chain(t), False: new_chain(t)}
            break
    if pos is not None:                                                        # belum selesai di akhir data
        px = float(C5[n - 1]); gr = ((px - pos['entry']) if pos['sup'] else (pos['entry'] - px)) / pos['dist']
        out.append(dict(symbol=symbol, sup=pos['sup'], d='Long' if pos['sup'] else 'Short', mode='mss_flip', entry=pos['entry'], sl=pos['sl'], tp=None,
                        dist=pos['dist'], rr=gr, gross_r=gr, why=None, t=pos['t'], entry_ts=int(TS5[pos['t']]), exit_ts=None, exit_px=px, exit_idx=n - 1, **pos['info']))
    return out


# ============================================================
# MODE bias_sweep: struktur = bias saja; entry limit setelah sweep + engulfing di dalam range
# ============================================================
def _tf_arrays(m5df, tf):
    ts = m5df['ts'].values.astype(np.int64)
    if tf == 5:
        return (ts,) + tuple(m5df[c].values.astype(float) for c in ('open', 'high', 'low', 'close'))
    step = tf * 60000
    d = m5df.assign(_g=ts // step).groupby('_g').agg(ts=('ts', 'first'), open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), n=('ts', 'count'))
    d = d[d['n'] == tf // 5].reset_index(drop=True)                 # hanya candle TF yang lengkap
    d['ts'] = (d['ts'] // step) * step
    return (d['ts'].values.astype(np.int64),) + tuple(d[c].values.astype(float) for c in ('open', 'high', 'low', 'close'))


def biassweep_signals(symbol, TS, O, H, L, C, st, M5=None, ev=None):
    n = len(C); N = BS_N
    replaying = False

    def TR(kind, ts, **kw):                                                   # debug: BS_TRACE=awal,akhir (ms epoch UTC) -> catat keputusan bot
        if _BS_TRACE is not None and _BS_TRACE[0] <= ts <= _BS_TRACE[1] and not replaying:
            _BS_LOG.append(dict(kind=kind, t=int(ts), **kw))
    def E(**kw):                                                              # log kejadian struktur H1 (hanya kalau ev diberikan)
        if ev is not None:
            ev.append(kw)
    m5mode = (BS_ENTRY == 'mss_m5' and M5 is not None and BS_TF > 5)
    strict = m5mode and BS_STRICT
    dual = m5mode and BS_DUAL
    fvgz = m5mode and BS_TRIGGER == 'fvg'
    endbrk = BS_M5_ENDBREAK and not dual            # dual: ujung bias tidak mengakhiri bias
    if m5mode:
        TSm, Om, Hm, Lm, Cm = M5; NM = BS_M5_N
    for k in ('mini_merge', 'mini_struct', 'fvgz_replay', 'mss_in_fvg', 'fvgz_first', 'pmfail_keep', 'fvgz_touch', 'fvgz_fail', 'fvgz_sl', 'fvgz_busy', 'zone_skip_cand', 'zone_drop', 'bs_p', 'bs_struct', 'bs_mss', 'bs_bias', 'bs_flipback', 'bs_clear', 'bs_sweep', 'bs_engulf', 'bs_setup', 'bs_cancel_tp', 'bs_cancel_bias', 'bs_fill', 'bs_pend_end', 'bs_cand_fail', 'bs_top_reset', 'bs_refresh', 'bs_eng_fail', 'bs_eng_wick', 'bs_pm', 'bs_pm_ok', 'bs_pm_fail', 'bs_pm_cancel', 'm5_touch', 'm5_touch_busy', 'm5_mss1', 'm5_wait_touch', 'm5_rr_skip', 'fib_skip_touch', 'warm_skip', 'm5_cancel_pm', 'pm_block', 'fvg_skip_cand', 'fvg_touch', 'fvg_mss_first', 'm5_newp', 'm5_noswing', 'm5_mss', 'm5_mss_skip', 'm5_cancel_top', 'm5_cancel_end', 'm5_cancel_bias'):
        st.setdefault(k, 0)
    new_chain = lambda reset: dict(reset=reset, p=None, first=None, prev=None, ns=0, sw=None, sw_px=None, hist=[], minis=[], mini_last_px=None, mini_last_idx=None)
    ch = {True: new_chain(0), False: new_chain(0)}
    bias = None; pend = None; pos = None; out = []; pm = None; trk = None
    # DUA ARAH: slot per arah (Long=True, Short=False). Variabel bias/trk/pend/pos = konteks slot yang sedang dimuat (cur). live = arah bias terbaru.
    S = {True: dict(bias=None, trk=None, pend=None, pos=None), False: dict(bias=None, trk=None, pend=None, pos=None)}
    live = None; cur = None

    def ctx_save():
        if cur is not None:
            S[cur].update(bias=bias, trk=trk, pend=pend, pos=pos)

    def ctx_load(d):
        nonlocal bias, trk, pend, pos, cur
        ctx_save()
        cur = d; s_ = S[d]
        bias = s_['bias']; trk = s_['trk']; pend = s_['pend']; pos = s_['pos']
          # pm = MSS yang menunggu struktur searah sebelum bias berubah

    def swing(sup, j, lo):
        return _mf_swing_at(L if sup else H, j, N, sup, lo)

    def set_bias(sup, kind, end, ext, ext_idx, p_idx, t, keep=None):
        nonlocal bias, pend, ch, pm, trk, live
        E(type='bias', sup=sup, kind=kind, prev=(None if bias is None else bias['sup']), end=float(end), ext=float(ext), ext_ts=int(TS[ext_idx]), t=int(TS[t]))
        if dual:                                                    # simpan konteks bias lama (tetap hidup di slot arahnya), muat slot arah bias baru (bias/limit/tracker lama di slot itu diganti; posisi terbuka tetap)
            src_ch_ = pm['chain'] if (pm is not None and pm['sup'] == sup and pm.get('chain') is not None) else ch.get(sup)   # rantai bias lama sampai saat MSS lawan terjadi
            ctx_load(sup); live = sup
            ob_ = S[not sup]['bias']
            if ob_ is not None and ob_.get('oc') is None:           # bias lama (arah lawan) MELANJUTKAN rantai P-nya sendiri (P terakhir tetap), bukan mulai dari nol
                if BS_OC_SEED and src_ch_ is not None:
                    oc_ = dict(src_ch_); oc_['hist'] = list(src_ch_['hist']); ob_['oc'] = oc_
                else:
                    ob_['oc'] = new_chain(t)
        if trk is not None:
            trk = None; st['m5_cancel_bias'] += 1
        pm = None
        if pend is not None:
            pend = None; st['bs_cancel_bias'] += 1
        bias = dict(sup=sup, kind=kind, end=float(end), ext=float(ext), ext_idx=int(ext_idx), p_idx=int(p_idx), cand=None, floor=None, touch=None, t=t, fib100=float(end), fib_src=None, zone=None, oc=None, cand_zone=None, fv=None, zin=None, zone_src=None)
        ch = {True: new_chain(t), False: new_chain(t)}
        if keep is not None and keep.get('sw') is not None and keep.get('ns', 0) >= 1:
            bias['zone_src'] = (int(keep['prev']), int(keep['p']), int(keep['sw']), int(keep['ns']), keep.get('touch_px'), keep.get('touch_kind'), tuple(keep['hist'][-8:]))
            bias['zone'] = float(keep['sw_px'])                    # ujung (bawah utk Long / atas utk Short) swing struktur terakhir yang mengkonfirmasi bias
        if keep is not None:                                        # strict: struktur yang MENGKONFIRMASI bias tetap dipakai (swing-nya yang harus di-break untuk MSS lawan), tidak ikut direset
            ch[not sup] = keep
        st['bs_bias'] += 1
        for tt in (range(ext_idx + 1, t) if not fvgz else ()):     # kandidat dari ujung atas (tanpa membuat setup dari masa lalu)
            cand_step(tt, False)

    def fib_range():
        """Range Fibonacci dari struktur H1. 100% = ujung bawah struktur H1 TERBARU: kalau sesudah bias terbentuk ada struktur baru (P menembus P sebelumnya) = low P baru itu, kalau lebih rendah dari ujung bias; selain itu ujung bias. Range melebar tiap struktur baru. 0% = titik tertinggi range (Short: terendah)."""
        if dual and cur != live:
            return None                                                           # Fibonacci hanya untuk bias live
        if strict:
            # Fibonacci pada struktur H1 AKTIF: 100% = ujung swing struktur TERBARU (swing yang harus di-break untuk MSS lawan). Struktur baru terbentuk -> 100% pindah ke swing struktur itu. 0% = titik tertinggi range (Short: terendah).
            c = ch[not bias['sup']]
            if c['sw'] is None or c['ns'] < 1:
                return None                                                       # belum ada struktur -> belum ada range
            return float(c['sw_px']), float(bias['ext']), int(c['sw']), int(c['ns'])
        return float(bias['fib100']), float(bias['ext']), bias['fib_src'], 0

    def fib_update():
        """Struktur H1 baru sesudah bias (P menembus P sebelumnya) dengan low lebih rendah (Short: lebih tinggi) dari 100% sekarang -> 100% pindah ke sana (range melebar). 100% tidak pernah menyempit."""
        sup = bias['sup']; arr = L if sup else H; c = ch[sup]
        if c['p'] is not None and c['ns'] >= 1:
            px = float(arr[c['p']])
            if (px < bias['fib100']) if sup else (px > bias['fib100']):
                bias['fib100'] = px; bias['fib_src'] = int(c['p'])

    def fib_depth(px):
        r_ = fib_range()
        if r_ is None or r_[0] == r_[1]:
            return None
        return (r_[1] - px) / (r_[1] - r_[0])

    def fib_ok(px):
        # kedalaman minimal BS_FIB_DEPTH; BOLEH melebihi 100% (asal MSS lawan belum terjadi lebih dulu)
        if not BS_FIB or (dual and cur != live):
            return True
        d_ = fib_depth(px)
        return d_ is not None and d_ >= BS_FIB_DEPTH - 1e-12

    def mini_scan(sup, s_idx, j):
        """Mini-struktur di dalam leg struktur (dari ujung swing s_idx sampai tertinggi j): P mini = fractal 1-1 (Long: high; Short: low) di (s_idx, j]; mini-struktur = P mini yang menembus P mini sebelumnya (wick); swing mini = titik terjauh di antara kedua P mini (bebas, tanpa syarat kiri-kanan)."""
        arr = L if sup else H; sa = H if sup else L
        mp = [i for i in range(s_idx + 1, j + 1) if _mf_swing_at(arr, i, N, sup, 0)]
        out = []; cur = None
        for i in mp:
            if cur is None:
                cur = i; continue
            if (arr[i] < arr[cur]) if sup else (arr[i] > arr[cur]):
                seg_ = sa[cur + 1:i]
                if len(seg_) == 0:
                    continue
                k2 = int(np.argmax(seg_) if sup else np.argmin(seg_))
                out.append(dict(p0=int(cur), p1=int(i), sw=int(cur + 1 + k2), swpx=float(seg_[k2])))
                cur = i
        return out

    def zs_dict(k):
        zs = k.get('zone_src')
        if zs is None:
            return None
        sup_ = k['sup']; mini_ = BS_MINI and len(zs) > 7
        sidx = zs[7] if mini_ else zs[2]
        d = dict(prev_ts=int(TS[zs[0]]), prev_px=float((H if sup_ else L)[zs[0]]), p_ts=int(TS[zs[1]]), p_px=float((H if sup_ else L)[zs[1]]),
                 sw_ts=int(TS[sidx]), sw_px=float((L if sup_ else H)[sidx]), ns=zs[3], thr_px=zs[4], thr_kind=zs[5],
                 plist=[(int(TS[i_]), float((H if sup_ else L)[i_])) for i_ in zs[6]])
        if mini_:
            d['mini_ts'] = int(TS[zs[2]]); d['mini_px'] = float((L if sup_ else H)[zs[2]])
            d['minis'] = [dict(p0_ts=int(TS[m_['p0']]), p0_px=float((H if sup_ else L)[m_['p0']]), p1_ts=int(TS[m_['p1']]), p1_px=float((H if sup_ else L)[m_['p1']]),
                               sw_ts=int(TS[m_['sw']]), sw_px=float(m_['swpx'])) for m_ in zs[10]]
        return d

    def zone_ok(lvl):
        """Long: ujung MSS (end) <= low <= ujung bawah swing struktur terbaru (zone). Short: zone <= high <= end."""
        z = bias.get('zone')
        if (not BS_ZONE) or z is None:
            return True
        zl_ = bias.get('zlo', bias['end'])
        return (zl_ <= lvl <= z) if bias['sup'] else (z <= lvl <= zl_)

    def zone_set(z, src=None):
        if fvgz and BS_FVG_TO_SWING and BS_ZONE and src != bias.get('zone_src'):
            if bias.get('fv') is not None:
                bias['fv_keep'] = bias['fv']
            bias['fv'] = None                                            # rentang FVG berubah (swing struktur terakhir bergeser): bangun ulang
        bias['zone'] = float(z); bias['zone_src'] = src             # src = (P awal, P yang menembus, swing, nomor struktur) indeks H1
        if trk is None and bias['cand'] is not None and bias['sup'] is not None and not zone_ok(float((L if bias['sup'] else H)[bias['cand']])):
            bias['cand'] = None; st['zone_drop'] += 1              # struktur baru membuat zona turun/naik: kandidat lama di luar zona dibuang

    def eff_swing(c, t):
        """Swing batas zona: swing struktur terakhir; kalau BS_ZONE_SWEEP2 dan struktur terakhir hanya sweep wick -> swing struktur kedua terakhir."""
        if BS_ZONE_SWEEP2 and c.get('ns', 0) >= 2 and c.get('sw_prev') is not None:
            pv, pn = c['prev'], c['p']
            sw_only = bool(float(C[pn:t + 1].max()) <= float(H[pv])) if bias['sup'] else bool(float(C[pn:t + 1].min()) >= float(L[pv]))
            if sw_only:
                return int(c['sw_prev']), float(c['sw_prev_px']), True
        return int(c['sw']), float(c['sw_px']), False

    def old_chain_step(t):
        """Bias lama (bukan live): hitung struktur searah biasnya sendiri (Long: P high yang menembus P sebelumnya; swing = low di antaranya) supaya zona low-nya ikut struktur terbaru."""
        c = bias['oc']; sc = not bias['sup']; arr = L if sc else H; j = t - N
        if j >= 0 and _mf_swing_at(arr, j, N, sc, c['reset']):
            if c['p'] is None:
                c['p'] = j; c['first'] = j; c['hist'].append(int(j))
            else:
                a_ = c['p']; body_ = MF_BODY and a_ != c['first'] and not BS_STRUCT_HIGHER
                thr = (min(O[a_], C[a_]) if sc else max(O[a_], C[a_])) if body_ else arr[a_]
                if ((arr[j] < thr) if BS_STRUCT_HIGHER else (arr[j] <= thr)) if sc else ((arr[j] > thr) if BS_STRUCT_HIGHER else (arr[j] >= thr)):
                    sa = H if sc else L
                    lo_, hi_ = (a_ + 1, j) if j - a_ > 1 else (a_, j + 1)
                    seg = sa[lo_:hi_]; k_ = int(np.argmax(seg) if sc else np.argmin(seg))
                    c['sw_prev'] = c['sw']; c['sw_prev_px'] = c['sw_px']; c['sw'] = lo_ + k_; c['sw_px'] = float(seg[k_]); c['prev'] = a_; c['p'] = j; c['ns'] += 1; c['hist'].append(int(j)); c['thr'] = float(thr); c['kind'] = 'body' if body_ else 'wick'
                    zone_set(c['sw_px'], (int(a_), int(j), int(lo_ + k_), int(c['ns']), float(thr), 'body' if body_ else 'wick', tuple(c['hist'][-8:])))
        if BS_ZONE_SWEEP2 and c['sw'] is not None and c['ns'] >= 1 and c.get('thr') is not None:
            si_, sp_, sw_flag = eff_swing(c, t)
            zs_cur = bias.get('zone_src')
            if zs_cur is None or bias.get('zone') != sp_ or int(zs_cur[2]) != si_:
                zone_set(sp_, (int(c['prev']), int(c['p']), si_, int(c['ns']), c['thr'], c['kind'], tuple(c['hist'][-8:])))

    def fvg_target(sup, lvl, tt):
        """FVG fresh H1 terdekat DI BAWAH lvl (Long; bullish FVG: low[i+1] > high[i-1], zona = high[i-1]..low[i+1]) atau DI ATAS lvl (Short; bearish FVG). 3 candle FVG ada di leg dari awal MSS (ujung bias) sampai titik tertinggi/terendah. Fresh (BS_FVG_GAP=0) = tidak ada candle lain (sesudah 3 candle FVG sampai candle H1 ke-tt) yang masuk ke gap. BS_FVG_GAP=1 (default): gap boleh sudah terisi sebagian; zona valid = sisa gap (edge = ujung terdalam yang sudah dimasuki harga), tertutup penuh = tidak valid. Edge = sisi zona yang pertama dikenai harga (Long: atas zona; Short: bawah zona)."""
        p0 = bias['p_idx']; e1 = bias['ext_idx']
        if e1 - p0 < 2:
            return None
        seg = (L if sup else H)[p0:e1 + 1]
        hit = np.where(seg == bias['end'])[0]
        st_i = p0 + (int(hit[0]) if len(hit) else 0)
        best = None
        for i in range(st_i + 1, e1):
            if sup:
                edge = float(L[i + 1]); far = float(H[i - 1])
                if edge <= far:
                    continue
                if BS_FVG_GAP:                                                     # sisa gap: far .. min(edge, low terendah sesudah FVG). Tertutup penuh (low <= far) = tidak valid
                    ml_ = float(L[i + 2:tt + 1].min()) if i + 2 <= tt else edge
                    if ml_ <= far:
                        continue
                    e_ = min(edge, ml_)
                    if e_ >= lvl:
                        continue
                    if best is None or e_ > best['edge']:
                        best = dict(edge=e_, far=far, i=i, edge0=edge)
                    continue
                if edge >= lvl:
                    continue
                fresh = (i + 2 > tt) or (float(L[i + 2:tt + 1].min()) > edge)
                if fresh and (best is None or edge > best['edge']):
                    best = dict(edge=edge, far=far, i=i)
            else:
                edge = float(H[i + 1]); far = float(L[i - 1])
                if edge >= far:
                    continue
                if BS_FVG_GAP:
                    mh_ = float(H[i + 2:tt + 1].max()) if i + 2 <= tt else edge
                    if mh_ >= far:
                        continue
                    e_ = max(edge, mh_)
                    if e_ <= lvl:
                        continue
                    if best is None or e_ < best['edge']:
                        best = dict(edge=e_, far=far, i=i, edge0=edge)
                    continue
                if edge <= lvl:
                    continue
                fresh = (i + 2 > tt) or (float(H[i + 2:tt + 1].max()) < edge)
                if fresh and (best is None or edge < best['edge']):
                    best = dict(edge=edge, far=far, i=i)
        if best is not None:
            best['ts'] = int(TS[best['i']])
        return best

    def cand_step(tt, live):
        """Satu langkah pencarian low/high di range bias pada candle tt.
        Kandidat = swing low (Short: swing high). Candle yang PERTAMA KALI menyentuh kandidat (wick) = candle sweep A. Kalau A close menembus level = terbreak -> gagal.
        Candle tepat sesudah A (tt = A+1) HARUS engulfing (close di atas high A, dan low-nya tidak di bawah low A = A tetap swing 1 kiri 1 kanan). Kalau tidak engulfing -> low gagal.
        Low gagal -> cari low lain yang LEBIH BAWAH dari low yang gagal (Short: lebih atas)."""
        nonlocal pend
        sup = bias['sup']; a = L if sup else H; j = tt - N
        if m5mode:
            # mode mss_m5: sentuhan low dicek di M5 (di loop utama). Di sini hanya replay masa lalu: low yang sudah tersentuh sebelum bias terbentuk dianggap terpakai.
            c0 = bias['cand']
            if (not live) and c0 is not None and tt > c0 and ((L[tt] <= a[c0]) if sup else (H[tt] >= a[c0])):
                bias['floor'] = float(a[c0]); bias['cand'] = None
        # (1) candle sesudah candle sweep A harus engulfing
        A = bias['touch']
        if (not m5mode) and A is not None and tt == A + 1:
            bias['touch'] = None; c0 = bias['cand']; e = tt
            body_ok = (C[e] > H[A]) if sup else (C[e] < L[A])                                   # close body menembus ujung wick candle sweep
            if MF_EQUAL == 'valid':                                                            # wick engulfing tidak boleh melebihi wick candle sweep (sama persis boleh)
                wick_ok = (L[e] >= L[A]) if sup else (H[e] <= H[A])
            else:                                                                              # default: sama persis dianggap melebihi/tidak valid (seperti swing 1 kiri 1 kanan)
                wick_ok = (L[e] > L[A]) if sup else (H[e] < H[A])
            if live and body_ok and not wick_ok:
                st['bs_eng_wick'] += 1
            eng = body_ok and wick_ok
            if eng:
                if live:
                    st['bs_engulf'] += 1
                    lim = (O[e] + C[e]) / 2.0; slp = ((L[e] if sup else H[e]) if BS_SL == 'eng' else (L[A] if sup else H[A]) if BS_SL == 'wick' else (H[A] + L[A]) / 2.0)
                    tp = max(bias['ext'], float(H[e])) if sup else min(bias['ext'], float(L[e]))
                    if pend is None and pos is None and ((tp > lim > slp) if sup else (tp < lim < slp)):
                        rr = abs(tp - lim) / abs(lim - slp)
                        pend = dict(sup=sup, limit=float(lim), sl=float(slp), tp=float(tp), rr=rr, t=tt,
                                    info=dict(bias_kind=bias['kind'], bias_end=bias['end'], cand_ts=int(TS[c0]), cand_px=float(a[c0]), sw_ts=int(TS[A]), sw_lo=float(L[A]), sw_hi=float(H[A]),
                                              eng_ts=int(TS[e]), eng_o=float(O[e]), eng_c=float(C[e]), set_ts=int(TS[tt])))
                        st['bs_setup'] += 1
                bias['cand'] = A                                       # low yang menyapu jadi kandidat berikutnya
            else:
                if live:
                    st['bs_eng_fail'] += 1
                bias['floor'] = float(a[c0]); bias['cand'] = None      # tidak engulfing = low gagal
        # (2) candle yang pertama kali menyentuh kandidat
        c0 = bias['cand']
        if (not m5mode) and c0 is not None and bias['touch'] is None and tt > c0:
            lvl = a[c0]
            if (L[tt] <= lvl) if sup else (H[tt] >= lvl):
                if sup:
                    bad = (min(O[tt], C[tt]) if BS_SWEEP == 'body' else C[tt]) < lvl
                else:
                    bad = (max(O[tt], C[tt]) if BS_SWEEP == 'body' else C[tt]) > lvl
                if bad:                                                   # close/body menembus = terbreak, bukan sweep wick
                    if live:
                        st['bs_cand_fail'] += 1
                    bias['floor'] = float(lvl); bias['cand'] = None
                else:
                    if live:
                        st['bs_sweep'] += 1
                    bias['touch'] = tt                                    # tunggu candle berikutnya: harus engulfing
        # (3) cari kandidat (swing low/high) baru
        if bias['cand'] is None and bias['touch'] is None and j >= 0 and swing(sup, j, bias['ext_idx']):
            fl = bias['floor']
            if not (fl is None or ((a[j] < fl) if sup else (a[j] > fl))):
                TR('cand', TS[tt], j_ts=int(TS[j]), px=float(a[j]), why='DITOLAK: tidak lebih ' + ('bawah' if sup else 'atas') + f' dari floor {fl}')
            elif m5mode and not fib_ok(float(a[j])):
                TR('cand', TS[tt], j_ts=int(TS[j]), px=float(a[j]), why='DITOLAK: Fibonacci')
            elif m5mode and not zone_ok(float(a[j])):
                if live:
                    st['zone_skip_cand'] += 1
                TR('cand', TS[tt], j_ts=int(TS[j]), px=float(a[j]), why='DITOLAK: di luar zona (' + ('harus di bawah ujung bawah swing struktur terbaru' if sup else 'harus di atas ujung atas swing struktur terbaru') + f' {bias.get("zone")}, sampai ujung MSS {bias["end"]})', live=live)
            else:                                                                 # kandidat baru harus lebih bawah (Long) / lebih atas (Short) dari low yang gagal
                tg_ = fvg_target(sup, float(a[j]), tt) if (m5mode and BS_FVG) else None
                if m5mode and BS_FVG and tg_ is None:
                    if live:
                        st['fvg_skip_cand'] += 1                                  # tidak ada FVG fresh di bawah low ini: bukan kandidat
                    TR('cand', TS[tt], j_ts=int(TS[j]), px=float(a[j]), why='DITOLAK: tidak ada FVG fresh ' + ('di bawah' if sup else 'di atas') + ' level ini', live=live)
                else:
                    bias['cand'] = j; bias['floor'] = None; bias['cand_fvg'] = tg_; bias['cand_zone'] = bias.get('zone')
                    TR('cand', TS[tt], j_ts=int(TS[j]), px=float(a[j]), why='JADI KANDIDAT', fvg=(None if tg_ is None else (tg_['edge'], tg_['far'], tg_['ts'])), live=live)

    def close_pos(p, t, px, why):
        if why == 'SL' and p['info'].get('trig') == 'fvg':
            st['fvgz_sl'] += 1                                      # MSS dari FVG ini kena SL = gagal: tunggu FVG lain
        gr = ((px - p['entry']) if p['sup'] else (p['entry'] - px)) / p['dist']
        TSx = TSm if p.get('m5') else TS
        out.append(dict(symbol=symbol, sup=p['sup'], d='Long' if p['sup'] else 'Short', mode='bias_sweep', entry=p['entry'], sl=p['sl'], tp=p['tp'], dist=p['dist'],
                        rr=p['rr'], gross_r=gr, why=why, t=p['t'], entry_ts=int(TSx[p['t']]), exit_ts=(int(TSx[t]) if why else None), exit_px=float(px), exit_idx=t, bs_m5=bool(p.get('m5')), **p['info']))


    def m5_best_swing(sup, a_i, b_i):
        """Swing M5 (NM kiri & NM kanan tidak melebihi) TERBAIK di antara indeks a_i dan b_i (eksklusif). Long: swing HIGH tertinggi; Short: swing LOW terendah. None kalau tidak ada yang valid."""
        arr = Hm if sup else Lm; best = None
        if not BS_M5_SWFRAC:
            if b_i - a_i < 2:
                return None
            seg = arr[a_i + 1:b_i]
            return a_i + 1 + int(np.argmax(seg) if sup else np.argmin(seg))
        for jj in range(a_i + 1, b_i):
            if _mf_swing_at(arr, jj, NM, not sup, 0):
                if best is None or ((arr[jj] > arr[best]) if sup else (arr[jj] < arr[best])):
                    best = jj
        return best

    def fv_rebuild(t):
        """Daftar FVG H1 yang MASIH ADA GAP-nya (sisa gap) di leg ujung MSS -> titik tertinggi, per candle H1 ke-t (inklusif)."""
        sup = bias['sup']; p0_ = bias['p_idx']; e1 = bias['ext_idx']; fv = {}; last_i = None
        zs_ = bias.get('zone_src')
        if BS_MINI and zs_ is not None and len(zs_) > 7:
            p0_ = int(zs_[7])                                                       # rentang FVG mulai dari ujung swing struktur
        if BS_FVG_TO_SWING and BS_ZONE and zs_ is not None:
            e1 = min(e1, int(zs_[2]))                                           # rentang FVG: ujung MSS -> candle swing struktur terakhir
        if e1 - p0_ >= 2:
            ar = L if sup else H
            hit = np.where(ar[p0_:e1 + 1] == bias['end'])[0]
            st_i = p0_ if (BS_MINI and zs_ is not None and len(zs_) > 7) else p0_ + (int(hit[0]) if len(hit) else 0)
            tail = ar[st_i + 2:t + 1]
            rc = (np.minimum.accumulate(tail[::-1])[::-1] if sup else np.maximum.accumulate(tail[::-1])[::-1]) if len(tail) else tail
            for i in range(st_i + 1, e1):
                if i + 1 > t:
                    break
                kk = i - st_i
                if sup:
                    e0 = float(L[i + 1]); far = float(H[i - 1])
                    if e0 <= far:
                        continue
                    last_i = i                                                     # FVG terakhir yang terbentuk di leg (walau sudah terisi)
                    ml = float(rc[kk]) if kk < len(rc) else e0
                    if (ml <= far) if BS_FVG_GAP else (ml <= e0):                  # BS_FVG_GAP=0: FRESH (gap belum dimasuki candle mana pun); 1: masih ada sisa gap
                        continue
                    fv[i] = dict(edge=(min(e0, ml) if BS_FVG_GAP else e0), far=far, edge0=e0, ts=int(TS[i]), used=False)
                else:
                    e0 = float(H[i + 1]); far = float(L[i - 1])
                    if e0 >= far:
                        continue
                    last_i = i
                    mh = float(rc[kk]) if kk < len(rc) else e0
                    if (mh >= far) if BS_FVG_GAP else (mh >= e0):
                        continue
                    fv[i] = dict(edge=(max(e0, mh) if BS_FVG_GAP else e0), far=far, edge0=e0, ts=int(TS[i]), used=False)
        prev_ = bias.pop('fv_keep', None)
        if prev_:                                                                  # rebuild karena zona berubah: FVG yang sudah dipakai tetap terpakai
            for i_, f_ in fv.items():
                if i_ in prev_ and prev_[i_]['used']:
                    f_['used'] = True
        bias['fv'] = fv; bias['fv_last'] = (max(fv) if fv else None)             # FVG TERAKHIR = FVG terakhir yang MASIH VALID (belum tertutup) di rentang ujung MSS -> swing, saat daftar dibangun; tidak berganti kalau nanti tertutup

    def fv_step(t):
        if bias.get('fv') is None:
            fv_rebuild(t); return
        sup = bias['sup']; fv = bias['fv']
        for i in list(fv):
            f = fv[i]
            if sup:
                if L[t] <= (f['far'] if BS_FVG_GAP else f['edge']):
                    del fv[i]
                elif L[t] < f['edge']:
                    f['edge'] = float(L[t])
            else:
                if H[t] >= (f['far'] if BS_FVG_GAP else f['edge']):
                    del fv[i]
                elif H[t] > f['edge']:
                    f['edge'] = float(H[t])

    def replay_from_zone(sup, a0, m, z):
        """Bangun ulang tracker M5 seolah-olah berjalan sejak candle masuk zona (a0) sampai sebelum candle FVG tersentuh (m). Tidak membuat trade; counter/log dibuang."""
        nonlocal trk, replaying
        snap = dict(st)
        replaying = True
        trk = dict(sup=sup, c0=max(int(np.searchsorted(TS, TSm[a0], 'right')) - 1, 0), T=a0, p0=a0, p=a0, sw=None, nP=0, hist=[(a0, None)], lvl=float((Lm if sup else Hm)[a0]),
                   fvg=None, fvg_hit=False, need_fvg=True, try_no=0, fib=(None, None, None, 0, None), trig='fvg', start='zona', zone_at=z, zin=a0,
                   zone_src=bias.get('zone_src'), replayed=True)
        for mm in range(a0, m):
            m5_step(mm)
            if trk is None:
                break
        replaying = False
        st.clear(); st.update(snap)
        return trk is not None

    def fvg_trigger(t, m):
        """Pemicu FVG. BS_ZONE_FIRST=1: pertama kali harga masuk zona -> tracker MSS M5 langsung mulai (tetap jalan walau harga keluar zona); FVG (sisa gap/fresh, di dalam zona) harus tersentuh SEBELUM MSS, kalau tidak MSS gugur (tidak valid) dan tunggu FVG disentuh -> cari MSS lagi. FVG yang sudah dipakai tidak dipakai lagi.
        BS_ZONE_FIRST=0: masuk zona -> tunggu FVG tersentuh -> baru tracker MSS mulai."""
        nonlocal trk
        sup = bias['sup']; fv = bias.get('fv')
        z = bias.get('zone') if BS_ZONE else None
        if BS_ZONE and z is None and BS_ZONE_REQ and (BS_MINI or BS_CONFIRM == 0):
            return                                                                  # belum ada struktur (dengan mini-struktur) di arah bias ini: belum ada zona
        bend = bias.get('zlo', bias['end'])
        first = False
        if BS_ZONE_FIRST:
            if (Cm[m] < bend) if sup else (Cm[m] > bend):                          # close M5 di luar ujung MSS: bukan di dalam zona
                return
            if bias.get('zin') is None:
                if z is not None and not ((Lm[m] <= z) if sup else (Hm[m] >= z)):
                    return                                                         # belum pernah masuk zona
                bias['zin'] = m; first = True                                      # candle M5 PERTAMA masuk zona (tidak direset saat keluar zona)
        else:
            if z is not None and not ((Lm[m] <= z) if sup else (Hm[m] >= z)):
                bias['zin'] = None                                                 # di luar zona: harus masuk zona lagi
                return
            if (Cm[m] < bend) if sup else (Cm[m] > bend):
                bias['zin'] = None
                return
            if bias.get('zin') is None:
                bias['zin'] = m
        if first and trk is None and pos is None and pend is None:                 # T1: langsung cari MSS saat pertama kali masuk zona
            bias['tries'] = bias.get('tries', 0) + 1
            st['m5_touch'] += 1; st['fvgz_first'] += 1; st['m5_noswing'] += 1
            c0 = max(int(np.searchsorted(TS, TSm[m], 'right')) - 1, 0)
            trk = dict(sup=sup, c0=c0, T=m, p0=m, p=m, sw=None, nP=0, hist=[(m, None)], lvl=float((Lm if sup else Hm)[m]),
                       fvg=None, fvg_hit=False, need_fvg=True, try_no=bias['tries'], fib=(None, None, None, 0, None),
                       trig='fvg', start='zona', zone_at=z, zin=m, zone_src=bias.get('zone_src'))
            TR('touch', TSm[m], res='MASUK ZONA PERTAMA KALI -> tracker MSS mulai (MSS sah kalau FVG sudah tersentuh)', zone=z)
        if not fv:
            return
        best = None
        for i, f in fv.items():
            if f['used']:
                continue
            if BS_FVG_SKIP_SWEEP and bias.get('sweep') and i == bias.get('fv_last'):   # struktur terakhir hanya sweep: FVG terakhir diabaikan
                continue
            fe = max(f['far'], bend) if sup else min(f['far'], bend)               # gap dipotong oleh ujung MSS (zona berakhir di ujung MSS)
            up = f['edge'] if z is None else (min(f['edge'], z) if sup else max(f['edge'], z))
            if (fe >= up) if sup else (fe <= up):                                  # tidak ada irisan gap dengan zona
                continue
            trig = up
            if not ((Lm[m] <= trig) if sup else (Hm[m] >= trig)):                  # belum disentuh
                continue
            f['used'] = True                                                       # tersentuh = terpakai (tiap FVG hanya satu kali, termasuk yang tersentuh saat tracker/posisi masih ada)
            if (Hm[m] < fe) if sup else (Lm[m] > fe):                              # candle seluruhnya di luar gap (melompati gap): tidak ada sentuhan di dalam gap
                continue
            if best is None or ((trig > best[0]) if sup else (trig < best[0])):
                best = (trig, i)
        if best is None:
            return
        f = fv[best[1]]
        if trk is not None:
            if trk.get('need_fvg') and not trk['fvg_hit']:                         # FVG tersentuh SEBELUM MSS: MSS berikutnya sah
                trk['fvg'] = dict(edge=f['edge'], far=f['far'], edge0=f['edge0'], ts=f['ts']); trk['fvg_hit'] = True; trk['fvg_m'] = m
                trk['sweep_touch'] = bool(bias.get('sweep')); trk['fvg_last_touch'] = bias.get('fv_last')
                st['fvgz_touch'] += 1; TR('trk', TSm[m], res='FVG tersentuh (sebelum MSS)', edge=f['edge'])
            return
        if pos is not None or pend is not None:
            st['fvgz_busy'] += 1; TR('touch', TSm[m], res='FVG tersentuh tapi dilewati (posisi/limit masih ada)', edge=f['edge']); return
        m_top = int(np.searchsorted(TSm, TS[bias['ext_idx']] + BS_TF * 60000, 'left'))
        a0 = min(max(bias['zin'], m_top), m)
        if BS_M5_P_AT_TOUCH and not BS_ZONE_FIRST:
            a0 = m                                                                  # P pertama dicari saat FVG tersentuh: P = candle sentuh
        if BS_M5_FROM_ZONE and BS_ZONE_FIRST and a0 < m and replay_from_zone(sup, a0, m, z):     # struktur M5 dibaca sejak masuk zona
            bias['tries'] = bias.get('tries', 0) + 1
            trk['try_no'] = bias['tries']
            trk['fvg'] = dict(edge=f['edge'], far=f['far'], edge0=f['edge0'], ts=f['ts']); trk['fvg_hit'] = True; trk['fvg_m'] = m
            trk['sweep_touch'] = bool(bias.get('sweep')); trk['fvg_last_touch'] = bias.get('fv_last')
            st['m5_touch'] += 1; st['fvgz_touch'] += 1; st['fvgz_replay'] += 1
            TR('touch', TSm[m], res='FVG TERSENTUH -> struktur M5 dibaca ulang sejak masuk zona', edge=f['edge'], far=f['far'], zone=z)
            return
        p0 = a0 + int(np.argmin(Lm[a0:m + 1]) if sup else np.argmax(Hm[a0:m + 1]))
        sw = m5_best_swing(sup, p0, m)
        if sw is None:
            st['m5_noswing'] += 1
        bias['tries'] = bias.get('tries', 0) + 1
        st['m5_touch'] += 1; st['fvgz_touch'] += 1
        c0 = max(int(np.searchsorted(TS, TSm[p0], 'right')) - 1, 0)
        trk = dict(sup=sup, c0=c0, T=m, p0=p0, p=p0, sw=sw, nP=0, hist=[(p0, sw)], lvl=float((Lm if sup else Hm)[p0]),
                   fvg=dict(edge=f['edge'], far=f['far'], edge0=f['edge0'], ts=f['ts']), fvg_hit=True, fvg_m=m, try_no=bias['tries'], fib=(None, None, None, 0, None),
                   trig='fvg', start='fvg', zone_at=z, zin=(bias['zin'] if (BS_M5_P_AT_TOUCH and not BS_ZONE_FIRST) else a0), zone_src=bias.get('zone_src'), sweep_touch=bool(bias.get('sweep')), fvg_last_touch=bias.get('fv_last'))
        TR('touch', TSm[m], res='FVG TERSENTUH -> TRACKER MSS MULAI', edge=f['edge'], far=f['far'], zone=z)

    def m5_start_trk(sup, c0, T):
        """Low H1 (kandidat c0) tersentuh di candle M5 ke-T. Ujung bawah M5 = low terendah M5 di dalam candle H1 c0; swing = high tertinggi (valid 1-1) dari ujung bawah itu sampai candle sentuh."""
        ms0 = int(np.searchsorted(TSm, TS[c0], 'left')); me0 = int(np.searchsorted(TSm, TS[c0] + BS_TF * 60000, 'left'))
        seg = Lm[ms0:me0] if sup else Hm[ms0:me0]
        p0 = ms0 + int(np.argmin(seg) if sup else np.argmax(seg))
        sw = m5_best_swing(sup, p0, T)
        if sw is None:
            st['m5_noswing'] += 1
        return dict(sup=sup, c0=c0, T=T, p0=p0, p=p0, sw=sw, nP=0, hist=[(p0, (sw if sw is not None else None))], lvl=float((Lm if sup else Hm)[p0]))

    def m5_step(m):
        """Satu candle M5 (indeks m) untuk tracker MSS. Urutan: batal? -> P baru (menembus P bawah) -> hitung ulang swing -> MSS (close menembus swing)?"""
        nonlocal trk, pos, pend
        k = trk; sup = k['sup']
        if (Hm[m] >= bias['ext']) if sup else (Lm[m] <= bias['ext']):                 # harga sampai titik tertinggi range: dicari ulang
            trk = None; bias['cand'] = None; bias['floor'] = None; st['m5_cancel_top'] += 1; TR('trk', TSm[m], res='tracker DIBATALKAN: harga sampai titik tertinggi/terendah range'); return
        if endbrk and ((Lm[m] <= bias['end']) if sup else (Hm[m] >= bias['end'])):                 # ujung bias tersentuh: bias akan berubah/kosong di akhir candle H1
            trk = None; bias['cand'] = None; st['m5_cancel_end'] += 1; return
        if k.get('wait'):                                                              # MSS-1 sudah terbentuk: tunggu ujung MSS-1 tersentuh
            if not ((Lm[m] <= k['uj_px']) if sup else (Hm[m] >= k['uj_px'])):
                return
            k['wait'] = False; k['T2'] = m; st['m5_wait_touch'] += 1
            k['p'] = k['uj_i']                                                         # P = ujung MSS-1
            k['sw'] = m5_best_swing(sup, k['m1'] - 1, m)                               # swing = high tertinggi dari awal break MSS-1 s/d ujung tersentuh
            k['sw2_0'] = k['sw']
        if k.get('fvg') is not None and not k['fvg_hit']:                                  # low sudah tersentuh: harus menyentuh FVG fresh dulu (dicek sebelum MSS di candle yang sama)
            if (Lm[m] <= k['fvg']['edge']) if sup else (Hm[m] >= k['fvg']['edge']):
                k['fvg_hit'] = True; k['fvg_m'] = m; st['fvg_touch'] += 1; TR('trk', TSm[m], res='FVG tersentuh', edge=k['fvg']['edge'])
        j = m - NM
        if j > k['p'] and _mf_swing_at(Lm if sup else Hm, j, NM, sup, k['p']):                # P baru (swing low 1-1) yang MENEMBUS P bawah sebelumnya
            if ((Lm[j] < Lm[k['p']]) if sup else (Hm[j] > Hm[k['p']])):
                nsw = m5_best_swing(sup, k['p'], j)
                k['p'] = j; k['nP'] += 1; st['m5_newp'] += 1
                if nsw is not None or BS_M5_STRICT_SW:                                 # strict: swing = swing struktur TERAKHIR saja (kosong kalau tidak ada swing valid di antara P)
                    k['sw'] = nsw
                k['hist'].append((j, k['sw']))
        if k.get('trig') == 'fvg' and k['sw'] is None and not BS_M5_STRICT_SW:         # belum ada swing: cari swing M5 pertama setelah P
            k['sw'] = m5_best_swing(sup, k['p'], m - NM + 1)
            if k['sw'] is not None:
                k['hist'][0] = (k['hist'][0][0], k['sw'])
        if k['sw'] is not None and (not BS_M5_STRICT_SW or k['nP'] >= BS_M5_MINSTRUCT) and ((Cm[m] > Hm[k['sw']]) if sup else (Cm[m] < Lm[k['sw']])):     # MSS: close M5 menembus swing
            if (k.get('fvg') is not None or k.get('need_fvg')) and not k['fvg_hit']:   # MSS keduluan sebelum menyentuh FVG: tidak valid (gugur), tunggu FVG disentuh
                st['fvg_mss_first'] += 1; TR('trk', TSm[m], res='MSS KEDULUAN (FVG belum tersentuh): ' + ('rantai dilanjutkan' if (BS_M5_KEEP_CHAIN and k.get('need_fvg')) else 'GUGUR'), swing=float((Hm if sup else Lm)[k['sw']]), close=float(Cm[m]))
                if BS_M5_KEEP_CHAIN and k.get('need_fvg'):
                    k.setdefault('early', []).append((int(TSm[m]), float((Hm if sup else Lm)[k['sw']]), float(Cm[m]), int(TSm[k['sw']])))
                    k['sw'] = None                                                      # swing terpakai; P terakhir tetap, rantai dilanjutkan
                    return
                bias['cand'] = None; bias['floor'] = float(k['lvl']); trk = None
                return
            fv_ = k.get('fvg')
            e0_ = None if fv_ is None else float(fv_.get('edge0', fv_['edge']))
            if BS_M5_ABOVE_FVG and e0_ is not None and not ((Cm[m] > e0_) if sup else (Cm[m] < e0_)):   # break MSS tidak di luar gap FVG: tidak valid
                st['mss_in_fvg'] += 1
                TR('trk', TSm[m], res='GUGUR: break MSS M5 tidak ' + ('di atas' if sup else 'di bawah') + ' gap FVG', close=float(Cm[m]), fvg_edge=e0_)
                bias['cand'] = None; bias['floor'] = float(k['lvl']); trk = None
                return
            if BS_M5_MSS2 and k.get('phase', 1) == 1:
                st['m5_mss1'] += 1
                uj_i = k['p'] + int(np.argmin(Lm[k['p']:m + 1]) if sup else np.argmax(Hm[k['p']:m + 1]))
                k.update(phase=2, wait=True, m1=m, uj_i=uj_i, uj_px=float((Lm if sup else Hm)[uj_i]), sw1=k['sw'], n1=len(k['hist']))
                return
            st['m5_mss'] += 1
            end_px = float(Lm[k['p']:m + 1].min()) if sup else float(Hm[k['p']:m + 1].max())
            ent = float(Cm[m]) if BS_M5_ENTRY == 'market' else float((Hm if sup else Lm)[k['sw']]); tp = float(bias['ext'])
            entry_at = 'swing'
            if BS_M5_ENTRY_FVG and BS_M5_ENTRY != 'market' and e0_ is not None:
                ent = e0_; entry_at = 'fvg'                                              # limit di tepi gap FVG (Long: gap atas; Short: gap bawah)
            ref_px = end_px; ref_i = None; sl_basis = 'ujung MSS'
            if BS_M5_SLMODE != 'low_mss':
                ref_i = k['p'] + int(np.argmin(Lm[k['p']:m + 1]) if sup else np.argmax(Hm[k['p']:m + 1]))
                if BS_M5_SLREF == 'body':
                    ref_px = float(min(Om[ref_i], Cm[ref_i]) if sup else max(Om[ref_i], Cm[ref_i])); sl_basis = 'ujung body MSS'
            if BS_M5_SLMODE == 'low_mss':                                              # cari ke belakang dari candle break: low M5 kiri-NM kanan-NM terdekat (harus di bawah entry)
                for jj in range(m - NM, k['p'] - 1, -1):
                    if jj >= NM and _mf_swing_at(Lm if sup else Hm, jj, NM, sup, 0) and ((Lm[jj] < ent) if sup else (Hm[jj] > ent)):
                        ref_i = jj; ref_px = float((Lm if sup else Hm)[jj]); sl_basis = 'low M5'; break
            slp = ref_px * (1 - BS_M5_SLBUF / 100.0) if sup else ref_px * (1 + BS_M5_SLBUF / 100.0)
            ok = (tp > ent > slp) if sup else (tp < ent < slp)
            if ok and abs(tp - ent) / abs(ent - slp) < BS_M5_MINRR - 1e-12:               # RR rencana di bawah minimum: jangan trade
                ok = False; st['m5_rr_skip'] += 1
            TR('trk', TSm[m], res=('MSS M5 -> limit dipasang' if (ok and pos is None and pend is None) else 'MSS M5 tapi DIBUANG (RR/TP/SL tidak valid atau posisi masih ada)'), entry=ent, sl=float(slp), tp=tp)
            if ok and pos is None and pend is None:
                swp = k['sw']
                info = dict(replayed=bool(k.get('replayed')), skip_mode=BS_FVG_SKIP_LAST, sweep=bool(k.get('sweep_touch')), fvg_last_ts=(None if k.get('fvg_last_touch') is None else int(TS[k['fvg_last_touch']])), early=k.get('early'), entry_at=entry_at, mss_close=float(Cm[m]), strict_sw=BS_M5_STRICT_SW, start=k.get('start'), zone_src=zs_dict(k), trig=k.get('trig', 'low'), zin_ts=(int(TSm[k['zin']]) if k.get('zin') is not None else None), zone_lo=bias.get('zlo', bias['end']), zone_hi=(k['zone_at'] if 'zone_at' in k else bias.get('cand_zone')), dual=dual, from_live=((cur == live) if dual else True), live_dir=(None if (not dual or live is None) else ('Long' if live else 'Short')), bias_kind=bias['kind'], bias_end=bias['end'], cand_ts=int(TS[k['c0']]), cand_px=k['lvl'], p0_ts=int(TSm[k['p0']]), touch_ts=int(TSm[k['T']]),
                            p_ts=int(TSm[k['p']]), p_px=float((Lm if sup else Hm)[k['p']]), n_newp=k['nP'], sw_ts=int(TSm[swp]), sw_px=float((Hm if sup else Lm)[swp]),
                            sw0_ts=(int(TSm[k['hist'][0][1]]) if k['hist'][0][1] is not None else None), sw0_px=(float((Hm if sup else Lm)[k['hist'][0][1]]) if k['hist'][0][1] is not None else None),
                            mss_ts=int(TSm[m]), fill_ts=int(TSm[m]), try_no=k.get('try_no', 1), **(dict(fvg_edge=k['fvg']['edge'], fvg_far=k['fvg']['far'], fvg_edge0=k['fvg'].get('edge0'), fvg_ts=k['fvg']['ts'], fvg_hit_ts=int(TSm[k['fvg_m']])) if k.get('fvg') is not None else {}), fib_lo=k['fib'][0], fib_hi=k['fib'][1], fib_src_ts=(int(TS[k['fib'][2]]) if k['fib'][2] is not None else None), fib_n=k['fib'][3], fib_depth=k['fib'][4],
                            **(dict(mss1_ts=int(TSm[k['m1']]), sw1_ts=int(TSm[k['sw1']]), sw1_px=float((Hm if sup else Lm)[k['sw1']]), uj_ts=int(TSm[k['uj_i']]), uj_px=k['uj_px'], touch2_ts=int(TSm[k['T2']]), n_hist1=k['n1'],
                                     sw20_ts=(int(TSm[k['sw2_0']]) if k.get('sw2_0') is not None else None), sw20_px=(float((Hm if sup else Lm)[k['sw2_0']]) if k.get('sw2_0') is not None else None)) if k.get('phase') == 2 else {}), sl_basis=sl_basis, sl_ref_px=ref_px, sl_ref_ts=(int(TSm[ref_i]) if ref_i is not None else int(TSm[int(np.argmin(Lm[k['p']:m + 1]) if sup else int(np.argmax(Hm[k['p']:m + 1]))) + k['p']])),
                            hist=[(int(TSm[a_]), float((Lm if sup else Hm)[a_]), (int(TSm[b_]) if b_ is not None else None), (float((Hm if sup else Lm)[b_]) if b_ is not None else None)) for a_, b_ in k['hist']])
                rr_ = abs(tp - ent) / abs(ent - slp)
                if BS_M5_ENTRY == 'market':
                    pos = dict(sup=sup, t=m, m5=True, entry=ent, sl=float(slp), tp=tp, dist=abs(ent - slp), rr=rr_, info=info)
                    st['signal'] += 1; st['bs_fill'] += 1
                else:
                    info['set_ts'] = int(TSm[m])
                    pend = dict(sup=sup, t=m, m5=True, limit=ent, sl=float(slp), tp=tp, rr=rr_, info=info)
                    st['bs_setup'] += 1
            elif not (tp > ent > slp if sup else tp < ent < slp) or pos is not None or pend is not None:
                st['m5_mss_skip'] += 1
            bias['cand'] = None; bias['floor'] = float(k['lvl']); trk = None             # low berikutnya harus LEBIH BAWAH (Short: lebih atas) dari low yang tadi disentuh

    def sweep_update(t):
        """Struktur terakhir hanya sweep? Long: P baru menembus P sebelumnya hanya lewat wick (tidak ada close H1 sejak P baru yang di atas high P sebelumnya). Short: cermin."""
        zs = bias.get('zone_src')
        if BS_FVG_SKIP_LAST == 'always':
            bias['sweep'] = True                                                   # FVG terakhir selalu diabaikan
            return
        if (not BS_FVG_SKIP_SWEEP) or zs is None:
            bias['sweep'] = False
            return
        pv, pn = zs[0], zs[1]
        if bias['sup']:
            bias['sweep'] = bool(float(C[pn:t + 1].max()) <= float(H[pv]))
        else:
            bias['sweep'] = bool(float(C[pn:t + 1].min()) >= float(L[pv]))

    def d_step(t):
        nonlocal trk
        if (H[t] >= bias['ext']) if bias['sup'] else (L[t] <= bias['ext']):     # harga MENYENTUH titik tertinggi (Short: terendah) range -> pencarian low direset, cari low baru sesudah candle ini
            bias['ext'] = float(max(bias['ext'], H[t]) if bias['sup'] else min(bias['ext'], L[t])); bias['ext_idx'] = t; bias['cand'] = None; bias['floor'] = None; bias['touch'] = None; bias['fv'] = None; bias['fv_keep'] = None; bias['zin'] = None
            st['bs_top_reset'] += 1
            trk = None
        if fvgz:
            fv_step(t)
            sweep_update(t)
        else:
            cand_step(t, True)

    def m5_body(t, m):
        """Semua candle M5 di dalam candle H1 ke-t: kelola posisi (SL dulu baru TP), mulai tracker saat low H1 tersentuh, jalankan MSS. Bias/kandidat yang dipakai = keadaan sampai close candle H1 sebelumnya (tanpa lookahead)."""
        nonlocal pos, trk, pend
        if pos is not None and pos.get('m5') and m > pos['t']:
            sup = pos['sup']
            if (Lm[m] <= pos['sl']) if sup else (Hm[m] >= pos['sl']):
                close_pos(pos, m, pos['sl'], 'SL'); pos = None
            elif (Hm[m] >= pos['tp']) if sup else (Lm[m] <= pos['tp']):
                close_pos(pos, m, pos['tp'], 'TP'); pos = None
        if pend is not None and pend.get('m5') and m > pend['t']:                  # limit: TP tersentuh dulu = batal, limit tersentuh = terisi
            sup = pend['sup']
            if (Hm[m] >= pend['tp']) if sup else (Lm[m] <= pend['tp']):
                pend = None; st['bs_cancel_tp'] += 1; TR('trk', TSm[m], res='limit BATAL: TP tersentuh sebelum limit terisi')
            elif (Lm[m] <= pend['limit']) if sup else (Hm[m] >= pend['limit']):
                info = dict(pend['info']); info['fill_ts'] = int(TSm[m])
                pos = dict(sup=sup, t=m, m5=True, entry=pend['limit'], sl=pend['sl'], tp=pend['tp'], dist=abs(pend['limit'] - pend['sl']), rr=pend['rr'], info=info)
                pend = None; st['bs_fill'] += 1; st['signal'] += 1
                if (Lm[m] <= pos['sl']) if sup else (Hm[m] >= pos['sl']):
                    close_pos(pos, m, pos['sl'], 'SL'); pos = None
        if bias is None:
            return
        if strict and pm is not None and not (dual and (cur != live or BS_DUAL_PM)):                                              # MSS lawan sudah terjadi lebih dulu (menunggu konfirmasi struktur): tidak boleh cari/entry baru; low yang tersentuh terpakai
            if trk is not None:
                trk = None; bias['cand'] = None; bias['floor'] = None; st['m5_cancel_pm'] += 1; TR('trk', TSm[m], res='tracker DIBATALKAN: MSS lawan terjadi lebih dulu')
            elif bias['cand'] is not None and bias['sup'] is not None:
                lv_ = (L if bias['sup'] else H)[bias['cand']]
                if (Lm[m] <= lv_) if bias['sup'] else (Hm[m] >= lv_):
                    bias['floor'] = float(lv_); bias['cand'] = None; st['pm_block'] += 1; TR('touch', TSm[m], lvl=float(lv_), res='dilewati: MSS lawan sudah terjadi (menunggu konfirmasi)')
            return
        if t < BS_WARMUP:                                                          # warm-up: belum boleh ada trade
            if bias['cand'] is not None and bias['sup'] is not None:
                lv_ = (L if bias['sup'] else H)[bias['cand']]
                if (Lm[m] <= lv_) if bias['sup'] else (Hm[m] >= lv_):
                    bias['floor'] = float(lv_); bias['cand'] = None; st['warm_skip'] += 1; TR('touch', TSm[m], lvl=float(lv_), res='dilewati: warm-up')
            return
        if fvgz:
            fvg_trigger(t, m)
        elif trk is None and bias['cand'] is not None and bias['sup'] is not None:
            sup = bias['sup']; c0 = bias['cand']; lvl = (L if sup else H)[c0]
            if (Lm[m] <= lvl) if sup else (Hm[m] >= lvl):
              if not fib_ok(float(lvl)):                                      # range melebar (struktur baru): low ini sudah di atas 50% range -> dilewati
                bias['floor'] = float(lvl); bias['cand'] = None; st['fib_skip_touch'] += 1; TR('touch', TSm[m], lvl=float(lvl), res='dilewati (Fibonacci)')
              elif pos is not None or pend is not None:                      # masih ada posisi/limit: low ini terpakai, cari yang lebih bawah
                bias['floor'] = float(lvl); bias['cand'] = None; st['m5_touch_busy'] += 1; TR('touch', TSm[m], lvl=float(lvl), res='dilewati (posisi/limit masih ada)')
              else:
                TR('touch', TSm[m], lvl=float(lvl), res='TRACKER MULAI', fvg=(None if bias.get('cand_fvg') is None else (bias['cand_fvg']['edge'], bias['cand_fvg']['far'], bias['cand_fvg']['ts'])))
                bias['tries'] = bias.get('tries', 0) + 1
                st['bs_sweep'] += 1; st['m5_touch'] += 1
                trk = m5_start_trk(sup, c0, m); trk['fvg'] = (bias.get('cand_fvg') if BS_FVG else None); trk['fvg_hit'] = False; trk['try_no'] = bias['tries']; trk['fib'] = ((fib_range() + (fib_depth(float(lvl)),)) if fib_range() is not None else (None, None, None, 0, None))
        if trk is not None:
            m5_step(m)

    def m5_loop(t):
        ms = int(np.searchsorted(TSm, TS[t], 'left')); me = int(np.searchsorted(TSm, TS[t] + BS_TF * 60000, 'left'))
        for m in range(ms, me):
            if dual and live is not None:
                for d_ in (live, not live):
                    ctx_load(d_); m5_body(t, m)
                ctx_load(live)
            else:
                m5_body(t, m)

    for t in range(n):
        if m5mode:
            m5_loop(t)
        # (a) posisi terbuka: SL dulu baru TP (konservatif)
        if pos is not None and not pos.get('m5') and t > pos['t']:
            sup = pos['sup']
            if (L[t] <= pos['sl']) if sup else (H[t] >= pos['sl']):
                close_pos(pos, t, pos['sl'], 'SL'); pos = None
            elif (H[t] >= pos['tp']) if sup else (L[t] <= pos['tp']):
                close_pos(pos, t, pos['tp'], 'TP'); pos = None
        # (a2) limit menunggu: TP tersentuh duluan = batal; kalau tidak dan limit tersentuh = terisi
        if pend is not None and not pend.get('m5') and t > pend['t']:
            sup = pend['sup']
            if (H[t] >= pend['tp']) if sup else (L[t] <= pend['tp']):
                pend = None; st['bs_cancel_tp'] += 1
            elif (L[t] <= pend['limit']) if sup else (H[t] >= pend['limit']):
                info = dict(pend['info']); info['fill_ts'] = int(TS[t])
                pos = dict(sup=sup, t=t, entry=pend['limit'], sl=pend['sl'], tp=pend['tp'], dist=abs(pend['limit'] - pend['sl']), rr=pend['rr'], info=info)
                pend = None; st['bs_fill'] += 1; st['signal'] += 1
                if (L[t] <= pos['sl']) if sup else (H[t] >= pos['sl']):           # terisi dan SL di candle yang sama
                    close_pos(pos, t, pos['sl'], 'SL'); pos = None
        # (b) ujung bias ter-break (wick menyentuh)
        if bias is not None and (endbrk or not m5mode) and t > bias['t'] and ((L[t] <= bias['end']) if bias['sup'] else (H[t] >= bias['end'])):
            if bias['kind'] == 'mss' and MF_SL_REV:
                seg = H[bias['p_idx']:t] if bias['sup'] else L[bias['p_idx']:t]
                far = float(seg.max() if bias['sup'] else seg.min())
                nsup = not bias['sup']; st['bs_flipback'] += 1
                set_bias(nsup, 'rev', far, (H[t] if nsup else L[t]), t, bias['p_idx'], t)
            else:
                bias = None; pm = None; st['bs_clear'] += 1
                if trk is not None:
                    trk = None; st['m5_cancel_bias'] += 1
                if pend is not None:
                    pend = None; st['bs_cancel_bias'] += 1
                ch = {True: new_chain(t), False: new_chain(t)}
        # (b2) MSS yang menunggu struktur: ujung MSS ter-break sebelum ada struktur searah -> gagal, bias tidak berubah
        if pm is not None and t > pm['t'] and ((L[t] <= pm['end']) if pm['sup'] else (H[t] >= pm['end'])):
            E(type='pm_fail', sup=pm['sup'], end=pm['end'], t=int(TS[t])); pm_f = pm; pm = None; st['bs_pm_fail'] += 1
            if strict:
                ch = {True: new_chain(t), False: new_chain(t)}
                if BS_PMFAIL_KEEP and pm_f.get('chain') is not None:             # rantai bias (yang menghasilkan MSS tadi) dipulihkan: P terakhir tetap; swing lama dikosongkan agar MSS butuh struktur baru (low/high baru melewati P)
                    rc_ = dict(pm_f['chain']); rc_['sw'] = None; rc_['sw_px'] = None
                    ch[pm_f['sup']] = rc_
                    st['pmfail_keep'] += 1
        # (c) rantai P / MSS -> bias
        sigs = []
        # strict: rantai yang jalan = bias Long -> rantai HIGH (sup=False) saja; bias Short -> rantai LOW saja; ada MSS menunggu konfirmasi -> hanya rantai searah MSS itu (hitung struktur, tanpa deteksi MSS); belum ada bias -> dua-duanya
        act_ch = ({not pm['sup']} if pm is not None else ({not bias['sup']} if bias is not None else {True, False})) if strict else {True, False}
        for sup in (True, False):
            if sup not in act_ch:
                continue
            c = ch[sup]; arr = L if sup else H; j = t - N
            if j >= 0 and _mf_swing_at(arr, j, N, sup, c['reset']):
                st['bs_p'] += 1
                if c['p'] is None:
                    c['p'] = j; c['first'] = j; c['hist'].append(int(j))
                else:
                    a_ = c['p']; body_ = MF_BODY and a_ != c['first'] and not BS_STRUCT_HIGHER
                    thr = (min(O[a_], C[a_]) if sup else max(O[a_], C[a_])) if body_ else arr[a_]
                    if ((arr[j] < thr) if BS_STRUCT_HIGHER else (arr[j] <= thr)) if sup else ((arr[j] > thr) if BS_STRUCT_HIGHER else (arr[j] >= thr)):
                        sa = H if sup else L
                        lo_, hi_ = (a_ + 1, j) if j - a_ > 1 else (a_, j + 1)
                        seg = sa[lo_:hi_]; k_ = int(np.argmax(seg) if sup else np.argmin(seg))
                        s_idx = lo_ + k_
                        merged_ = False; minis_ = []
                        if BS_MINI:
                            minis_ = mini_scan(sup, s_idx, j)
                            ok_ = len(minis_) >= 1                                     # struktur wajib punya minimal 1 mini-struktur
                            if ok_ and c['ns'] >= 1 and c.get('mini_last_px') is not None:   # dan pullback harus menembus swing mini-struktur terakhir struktur sebelumnya
                                ok_ = (float(H[a_:j + 1].max()) > c['mini_last_px']) if sup else (float(L[a_:j + 1].min()) < c['mini_last_px'])
                            if not ok_:                                                # bukan struktur: mini-struktur untuk struktur sebelumnya, P puncak bergeser
                                merged_ = True; st['mini_merge'] += 1
                                if c['ns'] >= 1:
                                    c['minis'].append(dict(p0=int(a_), p1=int(j), sw=int(s_idx), swpx=float(seg[k_])))
                                    c['mini_last_px'] = float(seg[k_]); c['mini_last_idx'] = int(s_idx)
                                c['p'] = j; c['hist'][-1] = int(j)
                                E(type='mini_merge', sup=sup, t=int(TS[t]), p_old=(int(TS[a_]), float(arr[a_])), p_new=(int(TS[j]), float(arr[j])), n=c['ns'], sw=(int(TS[s_idx]), float(seg[k_])))
                        if not merged_:
                            c['sw_prev'] = c['sw']; c['sw_prev_px'] = c['sw_px']; c['sw'] = lo_ + k_; c['sw_px'] = float(seg[k_]); c['prev'] = a_; c['p'] = j; c['ns'] += 1; c['hist'].append(int(j)); st['bs_struct'] += 1; c['touch_px'] = float(thr); c['touch_kind'] = 'body' if body_ else 'wick'
                            if BS_MINI:
                                c['minis'] = minis_; c['mini_last_px'] = float(minis_[-1]['swpx']); c['mini_last_idx'] = int(minis_[-1]['sw']); st['mini_struct'] += len(minis_)
                            E(type='struktur', sup=sup, n=c['ns'], t=int(TS[t]), p_old=(int(TS[a_]), float(arr[a_])), p_new=(int(TS[j]), float(arr[j])), thr=float(thr), basis=('body' if body_ else 'wick'),
                              sw=(int(TS[c['sw']]), c['sw_px']), pm=(None if pm is None else pm['sup']), bias=(None if bias is None else bias['sup']),
                              minis=[(int(TS[m_['p0']]), float(arr[m_['p0']]), int(TS[m_['p1']]), float(arr[m_['p1']]), int(TS[m_['sw']]), m_['swpx']) for m_ in minis_])
            if c['sw'] is not None and c['ns'] >= MF_MIN_STRUCT and not (strict and pm is not None) and ((C[t] > c['sw_px']) if sup else (C[t] < c['sw_px'])):
                sigs.append(sup)
        if bias is not None:
            fib_update()
            if BS_MINI and BS_ZONE and pm is None:                  # zona = dari ujung swing struktur terakhir sampai swing mini-struktur terakhir
                cc_ = ch[not bias['sup']]
                if cc_['sw'] is not None and cc_['ns'] >= 1 and cc_.get('mini_last_px') is not None:
                    zk_ = (cc_['ns'], cc_['mini_last_idx'], cc_['sw'])
                    if bias.get('zkey') != zk_:
                        bias['zkey'] = zk_; bias['zlo'] = float(cc_['sw_px'])
                        zone_set(cc_['mini_last_px'], (int(cc_['prev']), int(cc_['p']), int(cc_['mini_last_idx']), int(cc_['ns']), cc_.get('touch_px'), cc_.get('touch_kind'), tuple(cc_['hist'][-8:]),
                                                       int(cc_['sw']), float(cc_['sw_px']), float(cc_['mini_last_px']), list(cc_['minis'])))
            elif BS_ZONE and pm is None:                             # zona = swing struktur TERBARU dari rantai searah bias (saat MSS lawan menunggu, rantai itu sudah dipakai konfirmasi lawan: zona dibekukan)
                cc_ = ch[not bias['sup']]
                if cc_['sw'] is not None and cc_['ns'] >= 1:
                    si_, sp_, sw_flag = eff_swing(cc_, t)
                    zs_cur = bias.get('zone_src')
                    if bias.get('zone') != sp_ or (BS_ZONE_SWEEP2 and (zs_cur is None or int(zs_cur[2]) != si_)):
                        zone_set(sp_, (int(cc_['prev']), int(cc_['p']), si_, int(cc_['ns']), cc_.get('touch_px'), cc_.get('touch_kind'), tuple(cc_['hist'][-8:])))
        for sup in sigs:
            c = ch[sup]
            end = float(L[c['p']:t + 1].min()) if sup else float(H[c['p']:t + 1].max())
            seg = H[c['p']:t + 1] if sup else L[c['p']:t + 1]
            k_ = int(np.argmax(seg) if sup else np.argmin(seg))
            st['bs_mss'] += 1
            _act = ('searah' if (bias is not None and bias['sup'] == sup) else (('pm_diabaikan' if (pm is not None and pm['sup'] == sup) else ('pm_tunggu_ganti' if pm is not None else 'pm_tunggu')) if BS_CONFIRM > 0 else 'bias_langsung'))
            E(type='mss', sup=sup, t=int(TS[t]), close=float(C[t]), sw=(int(TS[c['sw']]), c['sw_px']), n=c['ns'], p_last=(int(TS[c['p']]), float((L if sup else H)[c['p']])), end=end,
              top=(int(TS[c['p'] + k_]), float(seg[k_])), action=_act, bias=(None if bias is None else bias['sup']), need=max(BS_CONFIRM, 1))
            if bias is not None and bias['sup'] == sup:
                # MSS searah dengan bias yang sudah ada: bias tetap, pencarian low/high, range dan limit TIDAK direset. Hanya ujung bias dipindah ke ujung MSS terbaru.
                bias['end'] = end; bias['kind'] = 'mss'; bias['p_idx'] = int(c['p']); bias['fv'] = None
                if (end < bias['fib100']) if sup else (end > bias['fib100']):
                    bias['fib100'] = end; bias['fib_src'] = None
                ch = {True: new_chain(t), False: new_chain(t)}
                st['bs_refresh'] += 1
                if pm is not None:                                             # MSS lawan yang menunggu struktur dibatalkan: bias masih sama
                    E(type='pm_cancel', sup=pm['sup'], t=int(TS[t])); pm = None; st['bs_pm_cancel'] += 1
            elif BS_CONFIRM > 0:
                if pm is not None and pm['sup'] == sup:                         # MSS searah dengan MSS yang sedang menunggu: diabaikan
                    ch[sup] = new_chain(t)
                else:                                                          # MSS lawan bias: bias BELUM berubah, tunggu struktur searah MSS
                    pm = dict(sup=sup, end=end, p_idx=int(c['p']), t=t, chain=c)
                    ch = {True: new_chain(t), False: new_chain(t)}
                    st['bs_pm'] += 1
            else:
                set_bias(sup, 'mss', end, float(seg[k_]), c['p'] + k_, c['p'], t)
            break
        # (c2) struktur searah MSS terbentuk (P2 menembus P awal sesudah MSS) -> bias berubah
        if pm is not None and ch[not pm['sup']]['ns'] >= max(BS_CONFIRM, 1):
            pseg = H[pm['p_idx']:t + 1] if pm['sup'] else L[pm['p_idx']:t + 1]
            pk = int(np.argmax(pseg) if pm['sup'] else np.argmin(pseg))
            st['bs_pm_ok'] += 1
            E(type='pm_ok', sup=pm['sup'], t=int(TS[t]), n=ch[not pm['sup']]['ns'])
            set_bias(pm['sup'], 'mss', pm['end'], float(pseg[pk]), pm['p_idx'] + pk, pm['p_idx'], t, keep=(ch[not pm['sup']] if strict else None))
        # (d) cari entry di dalam range bias (low terus dicari; low yang ter-break body gagal -> cari yang lebih bawah). Dual: dijalankan untuk bias live DAN bias lama.
        if dual and live is not None:
            for d_ in (live, not live):
                ctx_load(d_)
                if bias is not None:
                    if BS_ZONE and d_ != live and bias.get('oc') is not None:
                        old_chain_step(t)
                    d_step(t)
            ctx_load(live)
        elif bias is not None:
            d_step(t)
        if _BS_TRACE is not None and _BS_TRACE[0] <= TS[t] <= _BS_TRACE[1]:                    # debug: BS_TRACE=awal,akhir (ms epoch UTC)
            _BS_LOG.append(dict(t=int(TS[t]), o=float(O[t]), h=float(H[t]), l=float(L[t]), c=float(C[t]),
                                kind='h1', pm=(None if pm is None else ('L' if pm['sup'] else 'S')), trk=(None if trk is None else dict(lvl=trk['lvl'], T=int(TSm[trk['T']]), fvg_hit=trk.get('fvg_hit'))),
                                bias=(None if bias is None else (('L' if bias['sup'] else 'S') + ':' + bias['kind'])), end=(None if bias is None else bias['end']),
                                ext=(None if bias is None else bias['ext']), ext_ts=(None if bias is None else int(TS[bias['ext_idx']])),
                                cand=(None if bias is None or bias['cand'] is None else (int(TS[bias['cand']]), float((L if bias['sup'] else H)[bias['cand']]))),
                                floor=(None if bias is None else bias['floor']), pend=(None if pend is None else (pend['limit'], pend['sl'], pend['tp'])), pos=(pos is not None)))
    if dual:
        ctx_save()
        for d_ in (True, False):
            if S[d_]['pend'] is not None:
                st['bs_pend_end'] += 1
            if S[d_]['pos'] is not None:
                close_pos(S[d_]['pos'], len(Cm) - 1, float(Cm[-1]), None)
    else:
      if pend is not None:
        st['bs_pend_end'] += 1
      if pos is not None:
        if pos.get('m5'):
            close_pos(pos, len(Cm) - 1, float(Cm[-1]), None)
        else:
            px = float(C[n - 1]); close_pos(pos, n - 1, px, None)
    return out


# ============================================================
# RANGE CANDLE H1 (NS_MODE=range_h1)
# ============================================================
_RH_LOG = {}


def _rh_find(symbol, h1, st):
    """Cari range (inside candle) lalu amati sweep sisi inside. Return list setup (belum disimulasikan) + log range."""
    T = h1['ts'].values.astype(np.int64); H = h1['high'].values.astype(float)
    L = h1['low'].values.astype(float); C = h1['close'].values.astype(float)
    n = len(h1); setups = []; log = []; rid = 0; i = 1
    while i < n - 2:
        m, r = i, i + 1
        is_in = (H[r] < H[m] and L[r] > L[m]) if RH_INSIDE_STRICT else (H[r] <= H[m] and L[r] >= L[m])
        if not is_in:
            i += 1; continue
        if RH_M_NOT_INSIDE and H[m] <= H[m - 1] and L[m] >= L[m - 1]:
            i += 1; continue
        st['rh_range'] += 1; rid += 1
        hi, lo = float(H[m]), float(L[m])
        done = {}; dead = set(); k = r + 1; ev = []; end_txt = 'data habis'
        rg = dict(m=int(T[m]), r=int(T[r]), hi=hi, lo=lo, rhi=float(H[r]), rlo=float(L[r]), ev=ev, setups=[])
        resolved = lambda: all((sd in done) or (sd in dead) for sd in ('short', 'long'))
        while k < n:
            tk = _wib(int(T[k]))
            if RH_WAIT_MAX_H and k - r > RH_WAIT_MAX_H:
                st['rh_expired'] += 1; end_txt = f'kadaluarsa (lebih dari {RH_WAIT_MAX_H} jam tanpa sweep)'; break
            if H[k] > hi or L[k] < lo:
                st['rh_exit'] += 1; end_txt = f"{tk} candle keluar dari range M (wick melewati ujung range {'atas' if H[k] > hi else 'bawah'}) -> pengamatan selesai"; break
            up, dn = H[k] > H[r], L[k] < L[r]
            if C[k] > H[r] or C[k] < L[r]:
                st['rh_brk'] += 1
                sd_ = 'short' if C[k] > H[r] else 'long'
                if RH_BREAK_MODE == 'cancel':
                    end_txt = f'{tk} break (close di luar inside) -> pengamatan selesai'; break
                if sd_ not in dead:
                    ev.append(f"{tk} : close di luar inside ({'atas' if sd_ == 'short' else 'bawah'}) = break, sisi {sd_.upper()} mati")
                dead.add(sd_)
                if resolved():
                    end_txt = 'dua sisi sudah terpakai/mati'; k += 1; break
                k += 1; continue
            avail = [sd for sd in ('short', 'long') if sd not in done and sd not in dead]
            if up and dn:
                if len(avail) == 1:
                    side = avail[0]
                else:
                    st['rh_double'] += 1; ev.append(f'{tk} : wick dua sisi inside, dua sisi masih tersedia = ambigu, diabaikan'); k += 1; continue
            else:
                side = 'short' if up else ('long' if dn else None)
            if side and side not in done and side not in dead:
                short = side == 'short'
                entry = float((H[k] if short else L[k]) if RH_ENTRY_AT == 'sweep' else (H[r] if short else L[r]))
                if RH_SL_BASIS == 'entry':
                    sl = entry * (1 + RH_SL_BUF) if short else entry * (1 - RH_SL_BUF)
                else:
                    sl = float(H[k]) * (1 + RH_SL_BUF) if short else float(L[k]) * (1 - RH_SL_BUF)
                capped = False
                if RH_SL_CAP_RANGE:
                    if short and sl > hi:
                        sl = hi; capped = True
                    elif (not short) and sl < lo:
                        sl = lo; capped = True
                done[side] = len(setups)
                s = dict(rid=rid, short=short, k_ts=int(T[k]), s_hi=float(H[k]), s_lo=float(L[k]), entry=entry, sl=sl, tp=lo if short else hi,
                         place_ts=int(T[k]) + H1_MS, capped=capped, rg=rg)
                setups.append(s); rg['setups'].append(s); st['rh_setups'] += 1
                ev.append(f"{tk} : sweep sisi {'atas' if short else 'bawah'} inside -> {side.upper()}, limit {entry:.8g}, SL {sl:.8g}{' (dibatasi ujung range)' if capped else ''}" + ('' if RH_NOTP else f", TP {s['tp']:.8g}"))
                if not RH_TWO_WAY or resolved():
                    end_txt = 'dua sisi sudah terpakai/mati' if RH_TWO_WAY else 'sweep pertama (satu arah)'; k += 1; break
            k += 1
        if len(done) == 2:
            st['rh_both'] += 1
        rg['end'] = end_txt; log.append(rg)
        i = max(k, m + 1)
    return setups, log


def _rh_exit_range_tp(s, fill, TS5, H5, L5, ctx):
    """Tanpa TP awal. Tiap ada range baru (candle inside close) setelah limit terisi, TP dipasang di wick inside:
    Long -> high R baru, Short -> low R baru (RH_EXIT_TP_UPDATE=1: dipindah tiap range baru). Exit di TP atau SL; SL duluan kalau kena bersamaan."""
    short, sl = s['short'], s['sl']
    fts = int(TS5[fill]); s['fill_ts'] = fts
    idx = np.nonzero(ctx['ins'] & (ctx['T'] + H1_MS > fts))[0]
    bnd = [int(np.searchsorted(TS5, int(ctx['T'][j] + H1_MS))) for j in idx]
    tp = None; tp_j = None; tp_set = None; cur = fill; k = 0

    def first_hit(a, e, tp_):
        hs, ls = H5[a:e], L5[a:e]
        if short:
            slh = np.nonzero(hs >= sl)[0]; tph = np.nonzero(ls <= tp_)[0] if tp_ is not None else []
        else:
            slh = np.nonzero(ls <= sl)[0]; tph = np.nonzero(hs >= tp_)[0] if tp_ is not None else []
        i_sl = int(slh[0]) if len(slh) else None; i_tp = int(tph[0]) if len(tph) else None
        if i_sl is None and i_tp is None:
            return None
        if i_tp is None or (i_sl is not None and i_sl <= i_tp):
            return 'SL', a + i_sl
        return 'TP', a + i_tp
    while True:
        e = bnd[k] if k < len(bnd) else len(TS5)
        hit = first_hit(cur, e, tp)
        if hit:
            why, j2 = hit
            s.update(status='ok', why=why, exit_px=(sl if why == 'SL' else tp), exit_ts=int(TS5[j2]) + M5_MS, n_rng=k, tp_px=tp, tp_set_ts=tp_set,
                     tp_m=(int(ctx['T'][tp_j - 1]) if tp_j is not None else None), tp_r=(int(ctx['T'][tp_j]) if tp_j is not None else None))
            return
        if k >= len(bnd):
            s['status'] = 'open'; return
        jr = int(idx[k])
        if RH_EXIT_TP_UPDATE or tp is None:
            tp = float(ctx['L'][jr] if short else ctx['H'][jr]); tp_j = jr; tp_set = int(ctx['T'][jr] + H1_MS)
        cur = e; k += 1


def _rh_sim(s, TS5, H5, L5, ctx=None):
    """Fill + exit satu setup di M5 (SL duluan kalau SL dan TP tersentuh di candle M5 yang sama)."""
    short, entry, sl, tp = s['short'], s['entry'], s['sl'], s['tp']
    j = int(np.searchsorted(TS5, s['place_ts']))
    ttl_end = s['place_ts'] + RH_ORDER_TTL_H * H1_MS if RH_ORDER_TTL_H > 0 else None
    fill = None
    while j < len(TS5):
        if ttl_end is not None and TS5[j] >= ttl_end:
            s['status'] = 'batal'; return
        if (H5[j] >= entry) if short else (L5[j] <= entry):
            fill = j; break
        if (L5[j] <= tp) if short else (H5[j] >= tp):
            s['status'] = 'batal'; return                     # level ujung range lawan tersentuh sebelum limit terisi: setup batal
        j += 1
    if fill is None:
        s['status'] = 'nofill'; return
    s['fill_ts'] = int(TS5[fill])
    if RH_EXIT_MODE == 'range_tp':
        _rh_exit_range_tp(s, fill, TS5, H5, L5, ctx); return
    if RH_EXIT_MODE == 'range':
        fts = int(TS5[fill])
        idx = np.nonzero(ctx['ins'] & (ctx['T'] + H1_MS > fts))[0]
        if len(idx):
            jr = int(idx[0]); end_ts = int(ctx['T'][jr] + H1_MS); end5 = int(np.searchsorted(TS5, end_ts))
        else:
            jr = None; end5 = len(TS5)
        for j2 in range(fill, end5):
            if (H5[j2] >= sl) if short else (L5[j2] <= sl):
                s.update(status='ok', why='SL', exit_px=sl, exit_ts=int(TS5[j2]) + M5_MS); return
        if jr is None:
            s['status'] = 'open'; return
        s.update(status='ok', why='RANGE', exit_px=float(ctx['C'][jr]), exit_ts=end_ts, new_m=int(ctx['T'][jr - 1]), new_r=int(ctx['T'][jr])); return
    for j2 in range(fill, len(TS5)):
        if (H5[j2] >= sl) if short else (L5[j2] <= sl):
            s.update(status='ok', why='SL', exit_px=sl, exit_ts=int(TS5[j2]) + M5_MS); return
        if (L5[j2] <= tp) if short else (H5[j2] >= tp):
            s.update(status='ok', why='TP', exit_px=tp, exit_ts=int(TS5[j2]) + M5_MS); return
    s['status'] = 'open'


# ============================================================
# RANGE CANDLE H1 - METODE BREAK (RH_STRATEGY = fib | body | fvg)
# candle range M + candle inside R -> tunggu BREAK (close di luar wick M; sweep tidak menggagalkan), minimal RH_MIN_CANDLES_BEFORE_BREAK
# candle sesudah M tidak boleh break -> limit (Fibonacci / body / FVG) -> SL -> TP (swing H1 terakhir sebelum limit tersentuh / pergerakan terjauh)
# ============================================================
def _rhb_swing_tp(ctx, fill_ts, entry, short):
    """Swing H1 terakhir sebelum limit tersentuh (fractal 1 kiri 1 kanan; Long swing high, Short swing low).
    Candle H1 tempat limit tersentuh belum selesai, jadi hanya swing dengan j <= F-2. Swing di sisi rugi dari entry dilewati."""
    T, H, L = ctx['T'], ctx['H'], ctx['L']
    F = int(np.searchsorted(T, fill_ts, side='right')) - 1
    j = F - 2; skips = 0; lo_lim = max(1, j - RH_SWING_LOOKBACK)
    while j >= lo_lim:
        if short:
            if L[j] < L[j - 1] and L[j] < L[j + 1]:
                if L[j] < entry:
                    return float(L[j]), int(T[j]), skips
                skips += 1
        else:
            if H[j] > H[j - 1] and H[j] > H[j + 1]:
                if H[j] > entry:
                    return float(H[j]), int(T[j]), skips
                skips += 1
        j -= 1
    return None


def _rhb_find(h1, st, log):
    T = h1['ts'].values.astype(np.int64)
    O, H, L, C = (h1[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    n = len(h1); setups = []; i = 1
    while i < n - 2:
        m, r = i, i + 1
        is_in = (H[r] < H[m] and L[r] > L[m]) if RH_INSIDE_STRICT else (H[r] <= H[m] and L[r] >= L[m])
        if not is_in:
            i += 1; continue
        st['rh_range'] += 1
        hi, lo = float(H[m]), float(L[m])
        ev = []; rg = dict(m=int(T[m]), r=int(T[r]), hi=hi, lo=lo, ev=ev, end='data habis')
        k = r + 1; brk = None
        while k < n:
            if RH_WAIT_MAX_H and k - r > RH_WAIT_MAX_H:
                st['rh_expired'] += 1; rg['end'] = f'kadaluarsa (lebih dari {RH_WAIT_MAX_H} jam tanpa break)'; break
            if C[k] > hi:
                brk = 'up'; break                          # break: close di atas wick atas range
            if C[k] < lo:
                brk = 'down'; break                        # break: close di bawah wick bawah range
            if RH_NO_SWEEP and ((C[m] > O[m] and H[k] > hi) or (C[m] < O[m] and L[k] < lo)):
                brk = 'sweep'; break                       # wick sisi break disapu (close tetap di dalam range) sebelum break -> gugur
            k += 1                                         # sweep sisi berlawanan tidak menggagalkan, cari break terus
        if brk == 'sweep':
            st['rh_sweep'] += 1
            ev.append(f"{_wib(int(T[k]))} : {'wick atas' if C[m] > O[m] else 'wick bawah'} range disapu (close di dalam range) sebelum break -> range gugur")
            rg['end'] = 'sweep sebelum break, range gugur'; log.append(rg)
            i = max(k, m + 1); continue
        if brk is None:
            log.append(rg); break
        tk = _wib(int(T[k]))
        if k < m + RH_MIN_CANDLES_BEFORE_BREAK + 1:
            st['rh_early'] += 1
            ev.append(f"{tk} : break {'atas' if brk == 'up' else 'bawah'} di candle ke-{k - m} setelah range (minimal {RH_MIN_CANDLES_BEFORE_BREAK} candle tidak boleh break) -> range dibuang")
            rg['end'] = 'break terlalu cepat, range dibuang'; log.append(rg)
            i = max(k, m + 1); continue
        if RH_BREAK_WITH_BODY and not ((brk == 'up' and C[m] > O[m]) or (brk == 'down' and C[m] < O[m])):
            st['rh_wrongdir'] += 1
            warna = 'bullish' if C[m] > O[m] else 'bearish' if C[m] < O[m] else 'doji'
            ev.append(f"{tk} : break {'atas' if brk == 'up' else 'bawah'} tapi candle range {warna} (harus searah warna) -> range gugur")
            rg['end'] = 'break salah arah, range gugur'; log.append(rg)
            i = max(k, m + 1); continue
        st['rh_brk_up' if brk == 'up' else 'rh_brk_down'] += 1
        ev.append(f"{tk} : break {'atas' if brk == 'up' else 'bawah'} (close {C[k]:.8g})")
        short = brk == 'down'
        extra = {}
        if RH_STRATEGY == 'fvg':
            fv = []
            for c1 in range(r, k - 1 + (1 if RH_FVG_AFTER else 0)):
                c3 = c1 + 2
                if c3 >= n:
                    break                                  # candle ketiga FVG belum ada (data habis)
                if (brk == 'up' and L[c3] > H[c1]) or (brk == 'down' and H[c3] < L[c1]):
                    fv.append(c1)
            if not fv:
                st['rh_no_fvg'] += 1; ev.append('tidak ada FVG searah antara candle inside sampai candle break -> tidak entry')
                rg['end'] = 'tanpa FVG, tidak entry'; log.append(rg)
                i = max(k, m + 1); continue
            c1 = fv[-1] if RH_FVG_PICK == 'last' else fv[0]
            entry = float(L[c1] if short else H[c1])
            sl = float(H[c1]) * (1 + RH_FVG_SL_BUF) if short else float(L[c1]) * (1 - RH_FVG_SL_BUF)
            gap = (float(H[c1 + 2]), float(L[c1])) if short else (float(H[c1]), float(L[c1 + 2]))
            fvgs = None
            if RH_FVG_PICK == 'all':
                fvgs = [dict(c1=int(cq), idx=qi + 1, entry=float(L[cq] if short else H[cq]),
                             sl=(float(H[cq]) * (1 + RH_FVG_SL_BUF) if short else float(L[cq]) * (1 - RH_FVG_SL_BUF)),
                             gap=((float(H[cq + 2]), float(L[cq])) if short else (float(H[cq]), float(L[cq + 2]))),
                             avail=int(T[max(k, cq + 2)]) + H1_MS, near=float(H[cq + 2] if short else L[cq + 2])) for qi, cq in enumerate(fv)]
            extra = dict(c1=int(c1), n_fvg=len(fv), fvg_idx=fv.index(c1) + 1, gap=gap, fvgs=fvgs)
        else:
            body_hi, body_lo = float(max(O[m], C[m] if False else O[m])), 0.0
            body_hi, body_lo = float(max(O[m], C[m])), float(min(O[m], C[m]))
            if RH_STRATEGY == 'fib':
                entry = lo + RH_FIB_LEVEL * (hi - lo) if short else hi - RH_FIB_LEVEL * (hi - lo)
            else:
                entry = body_hi if short else body_lo
            sl = hi * (1 + RH_BODY_SL_BUF) if short else lo * (1 - RH_BODY_SL_BUF)
        s = dict(short=short, m=m, r=r, k=k, entry=float(entry), sl=float(sl), place_ts=int(T[max(k, extra['c1'] + 2) if 'c1' in extra else k]) + H1_MS, rng=(hi, lo), body=(float(O[m]), float(C[m])), rg=rg, brk_ts=int(T[k]), **extra)
        setups.append(s); st['rh_setups'] += 1
        ev.append(f"setup {'SHORT' if short else 'LONG'}: limit {entry:.8g}, SL {sl:.8g}")
        rg['end'] = 'setup dibuat'; log.append(rg)
        i = max(k, m + 1)
    return setups


def _rhb_m5_mss(s, TS5, O5, H5, L5, C5, used=None):
    """Setelah wick atas FVG H1 tersentuh (Short: wick bawah): cari MSS M5 pakai BODY. Long: P = body low yang ditembus body low lebih rendah (P baru),
    swing = body high tertinggi antara P lama dan P baru, MSS = close menembus swing. Entry limit di P lama (yang ditembus P terakhir sebelum break),
    SL = low candle pertama FVG bullish M5 (dari P baru sampai candle break, +1 candle sesudahnya boleh jadi candle ketiga). Short = cermin.
    Return (hasil|None, alasan, jumlah_mss_tanpa_fvg)."""
    short = s['short']; g = -1.0 if short else 1.0; n5 = len(TS5)
    if RH_M5_BODY == 'close':
        lo_b = hi_b = C5
    else:
        lo_b = np.minimum(O5, C5); hi_b = np.maximum(O5, C5)
    if short:
        Bl, Bh, Cm, Hm, Lm = -hi_b, -lo_b, -C5, -L5, -H5
    else:
        Bl, Bh, Cm, Hm, Lm = lo_b, hi_b, C5, H5, L5
    TB = Bl if RH_M5_TOUCH == 'body' else Lm      # body = hanya BODY M5 yang menyentuh level (sweep wick tidak dihitung) | wick = wick cukup
    trigs = s.get('trigs') or [(None, s['entry'], s['sl'], s['place_ts'], None)]      # (idx_fvg, level pemicu, SL H1, waktu FVG sudah lengkap, sisi gap terdekat)
    a_start = int(np.searchsorted(TS5, s.get('start_ts', 0)))
    first_touch = []
    for (_ix, _lv, _slh, _av, _nr) in trigs:
        a_j = max(int(np.searchsorted(TS5, _av)), a_start)
        w_ = np.nonzero(TB[a_j:] <= g * _lv)[0]
        first_touch.append(a_j + int(w_[0]) if len(w_) else n5 + 1)
    jmin = int(np.argmin(first_touch)); t0 = first_touch[jmin]
    if t0 > n5 - 1:
        return None, 'tidak tersentuh', 0
    inval = g * trigs[jmin][2]
    bk0 = int(np.searchsorted(TS5, s.get('brk_ts', 0)))
    arm_t = t0                                       # saat pengawasan titik tertinggi dimulai
    if RH_M5_HIGH_CANCEL and RH_M5_ARM == 'gap':
        arms = []
        for (_ix, _lv, _slh, _av, _nr) in trigs:
            if _nr is None:
                continue
            a_j = max(int(np.searchsorted(TS5, _av)), a_start)
            w_ = np.nonzero(Lm[a_j:] <= g * _nr)[0]      # gap tersentuh oleh wick atau body M5
            if len(w_):
                arms.append(a_j + int(w_[0]))
        if arms:
            arm_t = min(min(arms), t0)
    hi_ref = float(Hm[bk0:arm_t + 1].max()) if RH_M5_HIGH_CANCEL else None      # titik tertinggi (Short: terendah) sejak candle break sampai gap/pemicu tersentuh
    if hi_ref is not None and arm_t < t0 and (Hm[arm_t + 1:t0 + 1] >= hi_ref).any():
        return None, 'gugur tertinggi', 0                # setelah gap tersentuh harga mencapai titik tertinggi sebelum pemicu entry tersentuh
    Pref = None; pend = None; nofvg = 0
    for t in range(t0, n5):
        if hi_ref is not None and t > t0 and Hm[t] >= hi_ref:
            return None, 'gugur tertinggi', nofvg                          # harga mencapai titik tertinggi setelah pemicu tersentuh -> setup gugur
        if RH_M5_INVALID and Lm[t] <= inval:
            return None, 'gugur SL H1', nofvg
        j = t - 1
        if j >= t0 and j >= 1 and Bl[j] < Bl[j - 1] and Bl[j] <= Bl[t]:      # kiri strikt, kanan boleh sama (open candle = close sebelumnya, dasar body kembar)
            if Pref is None:
                Pref = j
            elif Bl[j] < Bl[Pref] or (RH_M5_P_EQ and Bl[j] <= Bl[Pref] + 1e-12):      # P baru lebih rendah dari P lama, atau SAMA (angka sama juga jadi struktur)
                pend = (Pref, j, float(Bh[Pref + 1:j].max())); Pref = j      # P lama ditembus P baru -> struktur; swing = body high tertinggi DI ANTARA kedua P (candle P sendiri tidak ikut)
        if pend is not None and t > pend[1] and Cm[t] > pend[2]:
            old, new, sw = pend
            key = (int(TS5[t]), bool(short))
            if used is not None and RH_M5_ONCE != 'off' and key in used:
                s['m5_reused'] = s.get('m5_reused', 0) + 1                    # MSS ini sudah dipakai trade lain
                if RH_M5_ONCE == 'drop':
                    return None, 'MSS sudah dipakai', nofvg
                pend = None; continue
            c1 = None
            if RH_M5_SL == 'fvg' or RH_M5_NEED_FVG or RH_M5_ENTRY == 'fvg':
                last_c1 = t - 1 if RH_M5_FVG_AFTER else t - 2
                for q in range(new, last_c1 + 1):
                    if q + 2 >= n5:
                        break
                    if Lm[q + 2] > Hm[q]:
                        c1 = q; break
                if c1 is None:
                    nofvg += 1; pend = None; continue
            if RH_M5_SL == 'mss':
                _src = Bl if RH_M5_SL_END == 'body' else Lm
                k_ = new + int(np.argmin(_src[new:t + 1])); sl_m = float(_src[k_]); sl_ts = int(TS5[k_])      # ujung MSS = titik terekstrem (body atau wick) dari P baru sampai candle break
            else:
                sl_m = float(Lm[c1]); sl_ts = int(TS5[c1])
            en_m = float(Hm[c1]) if RH_M5_ENTRY == 'fvg' else float(Cm[t]) if RH_M5_ENTRY == 'market' else float(sw) if RH_M5_ENTRY == 'swing' else float(Bl[old])      # fvg = wick atas candle pertama FVG M5 | market = close candle break MSS
            if not sl_m < en_m:
                nofvg += 1; pend = None; continue
            c3 = c1 + 2 if c1 is not None else None
            if used is not None:
                used.add(key)
            return dict(entry=g * en_m, sl=g * sl_m, place_ts=int(TS5[max(t, c3) if c3 is not None else t]) + M5_MS, touch_ts=int(TS5[t0]), old_ts=int(TS5[old]), old_px=g * float(Bl[old]),
                        new_ts=int(TS5[new]), new_px=float(g * Bl[new]), swing_px=g * sw, mss_ts=int(TS5[t]), mss_close=float(C5[t]), sl_ts=sl_ts,
                        hi_ref_px=(g * hi_ref if hi_ref is not None else None), arm_ts=int(TS5[arm_t]), trig_i=trigs[jmin][0], consumed=[trigs[q][0] for q in range(len(trigs)) if first_touch[q] <= t],
                        c1_ts=(int(TS5[c1]) if c1 is not None else None), c3_ts=(int(TS5[c3]) if c3 is not None else None),
                        gap=((float(Hm[c1] * g), float(Lm[c3] * g)) if c1 is not None else None), c1_hl=((float(H5[c1]), float(L5[c1])) if c1 is not None else None)), 'ok', nofvg
    return None, 'data habis tanpa MSS + FVG', nofvg


def _rhb_sim(s, TS5, H5, L5, ctx):
    short, entry, sl = s['short'], s['entry'], s['sl']
    if RH_M5_MSS:
        r5, why5, nf = _rhb_m5_mss(s, TS5, ctx['O5'], H5, L5, ctx['C5'], ctx.setdefault('used_mss', set()))
        s['m5_nofvg'] = nf
        if r5 is None:
            s['status'] = 'nomss'; s['why_nomss'] = why5; return
        if s.get('trigs') and r5.get('trig_i') is not None:
            f_ = s['fvgs'][r5['trig_i']]
            s.update(c1=f_['c1'], fvg_idx=f_['idx'], gap=f_['gap'], entry=f_['entry'], sl=f_['sl'])      # FVG H1 yang pertama tersentuh jadi pemicu
        s['h1_lvl'] = (s['entry'], s['sl'])
        entry, sl = r5['entry'], r5['sl']
        s.update(entry=entry, sl=sl, place_ts=r5['place_ts'], m5=r5)
    a = int(np.searchsorted(TS5, s['place_ts']))
    cancel_ts = None
    if RH_CANCEL_ON_RANGE:
        idx = np.nonzero(ctx['ins'] & (ctx['T'] + H1_MS > s['place_ts']))[0]
        if len(idx):
            cancel_ts = int(ctx['T'][idx[0]] + H1_MS)
    fill = None; j = a
    if RH_M5_ENTRY == 'market' and s.get('m5') and a < len(TS5):
        entry = float(ctx['O5'][a]); s['entry'] = entry          # market: terisi di open candle M5 sesudah candle break MSS
        if (entry <= sl) if not short else (entry >= sl):
            s['status'] = 'batal'; return                      # open sudah melewati SL
        fill = a; j = len(TS5)
    while j < len(TS5):
        if cancel_ts is not None and TS5[j] >= cancel_ts:
            s['status'] = 'batal'; return                  # range baru terbentuk sebelum limit terisi
        if (H5[j] >= entry) if short else (L5[j] <= entry):
            fill = j; break
        _hr = (s.get('m5') or {}).get('hi_ref_px')
        if _hr is not None and ((L5[j] <= _hr) if short else (H5[j] >= _hr)):
            s['status'] = 'gugur'; return                  # titik tertinggi tercapai sebelum limit terisi -> gugur
        j += 1
    if fill is None:
        s['status'] = 'nofill'; return
    fts = int(TS5[fill])
    if RH_TP_MODE == 'swing':
        sw = _rhb_swing_tp(ctx, fts, entry, short)
        if sw is None:
            s['status'] = 'batal'; return                  # tidak ada swing H1 di sisi untung
        tp, tp_ts, skips = sw
    else:
        kb = s['k']
        if short:
            tp = float(ctx['L'][kb]); tp_ts = int(ctx['T'][kb])
            if fill > a:
                q = a + int(np.argmin(L5[a:fill]))
                if L5[q] < tp:
                    tp, tp_ts = float(L5[q]), int(TS5[q])
            valid = tp < entry
        else:
            tp = float(ctx['H'][kb]); tp_ts = int(ctx['T'][kb])
            if fill > a:
                q = a + int(np.argmax(H5[a:fill]))
                if H5[q] > tp:
                    tp, tp_ts = float(H5[q]), int(TS5[q])
            valid = tp > entry
        skips = 0
        if not valid:
            s['status'] = 'batal'; return
    s.update(tp=tp, tp_ts=tp_ts, tp_skips=skips, fill_ts=fts)
    for j2 in range(fill, len(TS5)):
        if (H5[j2] >= sl) if short else (L5[j2] <= sl):
            s.update(status='ok', why='SL', exit_px=sl, exit_ts=int(TS5[j2]) + M5_MS); return
        if (L5[j2] <= tp) if short else (H5[j2] >= tp):
            s.update(status='ok', why='TP', exit_px=tp, exit_ts=int(TS5[j2]) + M5_MS); return
    s['status'] = 'open'


def _rhb_attempts(s0, TS5, H5, L5, ctx):
    """Satu range bisa menghasilkan beberapa entry berurutan: semua FVG H1 jadi pemicu M5. Entry kena SL -> tunggu FVG berikutnya yang belum tersentuh;
    entry kena TP / limit tidak terisi / MSS tidak ada / gugur -> range selesai. FVG yang sudah tersentuh saat MSS dianggap terpakai (1 MSS = 1 entry)."""
    fv = s0.get('fvgs')
    if not (RH_M5_MSS and fv):
        _rhb_sim(s0, TS5, H5, L5, ctx); yield s0; return
    remaining = list(range(len(fv))); start_ts = 0
    while remaining:
        s = dict(s0)
        s['trigs'] = [(i, fv[i]['entry'], fv[i]['sl'], fv[i]['avail'], fv[i]['near']) for i in remaining]; s['start_ts'] = start_ts
        _rhb_sim(s, TS5, H5, L5, ctx)
        yield s
        if s['status'] == 'ok' and s.get('why') == 'SL':
            done = set(s['m5']['consumed'])
            remaining = [i for i in remaining if i not in done]; start_ts = s['exit_ts']
        else:
            break


def rangeh1_break_process(symbol, m5df):
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64); H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float)
    O5 = m5df['open'].values.astype(float); C5 = m5df['close'].values.astype(float)
    h1 = build_h1(m5df)
    st = dict(rh_sweep=0, rh_follow=0, rh_follow_high=0, rh_gugur_hi=0, rh_nomss_high=0, rh_wrongdir=0, rh_m5_reused=0, rh_nomss=0, rh_nomss_touch=0, rh_nomss_inv=0, rh_nomss_end=0, rh_m5_nofvg=0, rh_range=0, rh_early=0, rh_brk_up=0, rh_brk_down=0, rh_no_fvg=0, rh_setups=0, rh_expired=0, rh_cancel=0, rh_nofill=0, rh_open=0,
              rh_exit=0, rh_brk=0, rh_double=0, rh_both=0, rh_capped=0)
    log = []
    setups = _rhb_find(h1, st, log)
    Th, Hh, Lh, Ch = (h1[x].values for x in ('ts', 'high', 'low', 'close'))
    Th = Th.astype(np.int64); Hh = Hh.astype(float); Lh = Lh.astype(float); Ch = Ch.astype(float)
    ins = np.zeros(len(h1), dtype=bool)
    if RH_INSIDE_STRICT:
        ins[1:] = (Hh[1:] < Hh[:-1]) & (Lh[1:] > Lh[:-1])
    else:
        ins[1:] = (Hh[1:] <= Hh[:-1]) & (Lh[1:] >= Lh[:-1])
    ctx = dict(T=Th, C=Ch, H=Hh, L=Lh, ins=ins, O5=O5, C5=C5)
    cands = []
    setups.sort(key=lambda x: x['place_ts'])                 # setup paling awal dapat MSS lebih dulu (1 MSS = 1 trade)
    for s0 in setups:
      for att, s in enumerate(_rhb_attempts(s0, TS5, H5, L5, ctx), start=1):
          st['rh_m5_nofvg'] += s.get('m5_nofvg', 0); st['rh_m5_reused'] += s.get('m5_reused', 0)
          if att > 1:
              st['rh_follow'] += 1                                        # percobaan lanjutan (FVG berikutnya setelah entry sebelumnya kena SL)
          if s['status'] == 'nomss':
              if att == 1:
                  st['rh_nomss'] += 1
                  st[{'tidak tersentuh': 'rh_nomss_touch', 'gugur SL H1': 'rh_nomss_inv', 'gugur tertinggi': 'rh_nomss_high'}.get(s['why_nomss'], 'rh_nomss_end')] += 1
              elif s['why_nomss'] == 'gugur tertinggi':
                  st['rh_follow_high'] += 1
              continue
          if s['status'] == 'gugur':
              st['rh_gugur_hi'] += 1; continue
          if s['status'] == 'batal':
              st['rh_cancel'] += 1; continue
          if s['status'] == 'nofill':
              st['rh_nofill'] += 1; continue
          dist = abs(s['entry'] - s['sl']); rr = abs(s['tp'] - s['entry']) / dist
          why = s.get('why')
          if s['status'] == 'open':
              st['rh_open'] += 1; why = None
          xp = s.get('exit_px')
          gross = None if why is None else (((s['entry'] - xp) if s['short'] else (xp - s['entry'])) / dist)
          cands.append(dict(symbol=symbol, sup=not s['short'], d='Short' if s['short'] else 'Long', mode='range_h1', rh_kind='break', entry=s['entry'], sl=s['sl'], tp=s['tp'],
                            rr=rr, dist=dist, entry_ts=s['fill_ts'], exit_ts=(s.get('exit_ts') if why else None), exit_px=xp, why=why, gross_r=gross, place_ts=s['place_ts'],
                            m_ts=int(Th[s['m']]), r_ts=int(Th[s['r']]), b_ts=int(Th[s['k']]), b_close=float(Ch[s['k']]), rg_hi=s['rng'][0], rg_lo=s['rng'][1], body=s['body'],
                            tp_ts=s['tp_ts'], tp_skips=s['tp_skips'], sl_pct=dist / s['entry'] * 100, tp_pct=abs(s['tp'] - s['entry']) / s['entry'] * 100,
                            c1_ts=(int(Th[s['c1']]) if 'c1' in s else None), fvg_n=s.get('n_fvg'), fvg_idx=s.get('fvg_idx'), gap=s.get('gap'), attempt=att,
                            c1_hl=((float(Hh[s['c1']]), float(Lh[s['c1']])) if 'c1' in s else None),
                            fvg_ts3=((int(Th[s['c1'] + 1]), int(Th[s['c1'] + 2])) if 'c1' in s else None), m5=s.get('m5'), h1_lvl=s.get('h1_lvl')))
    st['h1'] = len(h1)
    _RH_LOG[symbol] = dict(log=log, first=int(h1['ts'].iloc[0]) if len(h1) else None, last=int(h1['ts'].iloc[-1]) if len(h1) else None, n=len(h1))
    return cands, st


def _rhb_block(k, tr):
    gross = tr['r'] + tr['fee_r']; short = tr['d'] == 'Short'
    o = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {gross:+.2f}R", f"Fee : {-tr['fee_r']:+.2f}R",
         f"Exit oleh : {tr['why']} kena", f"Candle range (M) : {_wib(tr['m_ts'])}", f"Range atas (high M) : {tr['rg_hi']:.8g}", f"Range bawah (low M) : {tr['rg_lo']:.8g}",
         f"Candle inside (R) : {_wib(tr['r_ts'])}", f"Candle break (B) arah {'bawah' if short else 'atas'} : {_wib(tr['b_ts'])}, close {tr['b_close']:.8g}"]
    if RH_STRATEGY == 'fvg':
        o += [f"FVG {'bearish' if short else 'bullish'} ditemukan : {tr['fvg_n']} (dipakai yang ke-{tr['fvg_idx']})",
              f"FVG candle 1 / 2 / 3 : {_wib(tr['c1_ts'])} / {_wib(tr['fvg_ts3'][0])} / {_wib(tr['fvg_ts3'][1])}", f"Gap FVG : {min(tr['gap']):.8g} sampai {max(tr['gap']):.8g}",
              f"Wick candle 1 FVG : high {tr['c1_hl'][0]:.8g}, low {tr['c1_hl'][1]:.8g}"]
    else:
        o.append(f"Candle range M : open {tr['body'][0]:.8g}, close {tr['body'][1]:.8g} (body {min(tr['body']):.8g} sampai {max(tr['body']):.8g})")
        if RH_STRATEGY == 'fib':
            o.append(f"Fibonacci : 0% = {(tr['rg_lo'] if short else tr['rg_hi']):.8g}, 100% = {(tr['rg_hi'] if short else tr['rg_lo']):.8g}, entry di {RH_FIB_LEVEL * 100:g}% = {(tr['h1_lvl'][0] if tr.get('h1_lvl') else tr['entry']):.8g}")
    m5 = tr.get('m5')
    if m5:
        if tr.get('attempt', 1) > 1:
            o.append(f"Percobaan ke- dalam range ini : {tr['attempt']} (entry sebelumnya kena SL, menunggu FVG berikutnya)")
        if m5.get('hi_ref_px') is not None:
            o.append(f"Pengawasan titik tertinggi mulai ({'gap FVG H1 tersentuh' if RH_M5_ARM == 'gap' and RH_STRATEGY == 'fvg' else 'pemicu tersentuh'}) : {_wib(m5['arm_ts'])}, titik {'terendah' if short else 'tertinggi'} {m5['hi_ref_px']:.8g}")
        if len(m5.get('consumed') or []) > 1:
            o.append(f"FVG H1 yang sudah tersentuh saat MSS (dianggap terpakai) : {len(m5['consumed'])} dari {tr['fvg_n']}")
        _hl = tr.get('h1_lvl')
        o += ([f"Level pemicu H1 ({'Fibonacci ' + format(RH_FIB_LEVEL * 100, 'g') + '%' if RH_STRATEGY == 'fib' else 'wick FVG' if RH_STRATEGY == 'fvg' else 'ujung body'}) : {_hl[0]:.8g}", ] + ([f"Batas gugur H1 (SL H1) : {_hl[1]:.8g}"] if RH_M5_INVALID else []) if _hl else [])
        o += [f"Level H1 tersentuh BODY (M5) : {_wib(m5['touch_ts'])}", f"P lama (ditembus P terakhir) : {_wib(m5['old_ts'])}, {m5['old_px']:.8g}", f"P baru (menembus) : {_wib(m5['new_ts'])}, {m5['new_px']:.8g}",
              f"Swing yang di-break{' (titik entry)' if RH_M5_ENTRY == 'swing' else ''} : {m5['swing_px']:.8g}", f"MSS M5 (close break swing) : {_wib(m5['mss_ts'])}, close {m5['mss_close']:.8g}"]
        if m5.get('c1_ts'):
            o += [f"FVG M5 candle 1 / 3 : {_wib(m5['c1_ts'])} / {_wib(m5['c3_ts'])}", f"Gap FVG M5 : {min(m5['gap']):.8g} sampai {max(m5['gap']):.8g}", f"Wick candle 1 FVG M5 : high {m5['c1_hl'][0]:.8g}, low {m5['c1_hl'][1]:.8g}"]
        o.append(f"Entry {'market' if RH_M5_ENTRY == 'market' else 'limit'} di : {'open candle M5 sesudah candle break MSS' if RH_M5_ENTRY == 'market' else 'wick ' + ('bawah' if short else 'atas') + ' candle pertama FVG M5' if RH_M5_ENTRY == 'fvg' else 'swing yang di-break' if RH_M5_ENTRY == 'swing' else 'P lama'}")
        o.append(f"SL di {('ujung ' + ('body' if RH_M5_SL_END == 'body' else 'wick') + ' MSS (titik terekstrem P baru sampai break)') if RH_M5_SL == 'mss' else 'ujung wick candle 1 FVG M5'} : {_wib(m5['sl_ts'])}")
    _mk = bool(m5) and RH_M5_ENTRY == 'market'
    o += [f"{'Order market dikirim' if _mk else 'Limit dipasang'} ({'setelah MSS M5' + (' + FVG M5' if m5.get('c1_ts') else '') if m5 else 'setelah B close'}) : {_wib(tr['place_ts'])}", f"{'Order market terisi' if _mk else 'Limit terisi'} (candle M5) : {_wib(tr['entry_ts'])}", f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}",
          (f"TP (swing H1 terakhir sebelum limit tersentuh) : {tr['tp']:.8g}" if RH_TP_MODE == 'swing' else f"TP (pergerakan terjauh break sampai limit terisi) : {tr['tp']:.8g}"),
          (f"TP terbentuk pada (candle H1 swing) : {_wib(tr['tp_ts'])}" if RH_TP_MODE == 'swing' else f"TP terbentuk pada : {_wib(tr['tp_ts'])}")]
    if RH_TP_MODE == 'swing' and tr.get('tp_skips'):
        o.append(f"Swing dilewati (di sisi rugi dari entry) : {tr['tp_skips']}")
    dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    o += [f"Jarak SL : {tr['sl_pct']:.2f}%", f"Jarak TP : {tr['tp_pct']:.2f}%", f"RR rencana : 1:{tr['rr']:.2f}", f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {tr['exit_px']:.8g}",
          f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]
    return o


def _rhb_exit_lines(trs):
    rt = [t for t in trs if t.get('mode') == 'range_h1' and t.get('rh_kind') == 'break']
    if not rt:
        return []
    bs = [t for t in rt if t['why'] == 'SL']; bt = [t for t in rt if t['why'] == 'TP']
    hold = [(t['exit_ts'] - t['entry_ts']) / 3600000 for t in rt]
    return ["", "RINCIAN EXIT", f"Exit karena SL : {len(bs)} trade, total {sum(t['r'] for t in bs):.2f}R",
            f"Exit karena TP : {len(bt)} trade, menang {sum(1 for t in bt if t['r'] > 0)}, kalah {sum(1 for t in bt if t['r'] <= 0)}, total {sum(t['r'] for t in bt):.2f}R (kotor {sum(t['r'] + t['fee_r'] for t in bt):.2f}R)",
            f"Rata-rata lama posisi : {sum(hold) / len(hold):.1f} jam (terlama {max(hold):.1f} jam)",
            f"Hasil terbaik / terburuk : {max(t['r'] for t in rt):+.2f}R / {min(t['r'] for t in rt):+.2f}R", ""]


def _rhb_funnel(f):
    o = [f"Candle H1 dibaca : {f.get('h1', 0)}", f"Range terbentuk (inside candle) : {f.get('rh_range', 0)}",
         f"Break terlalu cepat (sebelum {RH_MIN_CANDLES_BEFORE_BREAK} candle setelah range, range dibuang) : {f.get('rh_early', 0)}",
         f"Break ke atas : {f.get('rh_brk_up', 0)}", f"Break ke bawah : {f.get('rh_brk_down', 0)}"]
    if RH_STRATEGY == 'fvg':
        o.append(f"Break tanpa FVG searah (tidak entry) : {f.get('rh_no_fvg', 0)}")
    o += [f"Range kadaluarsa (batas tunggu) : {f.get('rh_expired', 0)}", f"Setup (break candle range) : {f.get('rh_setups', 0)}",
          f"Limit batal (range baru dulu / swing atau TP tidak valid) : {f.get('rh_cancel', 0)}", f"Limit belum terisi di akhir data : {f.get('rh_nofill', 0)}",
          f"Posisi terbuka di akhir data : {f.get('rh_open', 0)}"]
    return o


def _rhb_struct_txt(only=None):
    syms = [only] if only else list(_RH_LOG)
    o = ["RANGE CANDLE H1 (metode break) - daftar range (inside candle) dan apa yang terjadi sesudahnya. Tanpa trade.",
         f"Waktu = WIB, candle H1 ditulis jam BUKA-nya. Strategi : {RH_STRATEGY}. Minimal {RH_MIN_CANDLES_BEFORE_BREAK} candle sesudah candle range tidak boleh break.", ""]
    for sy in syms:
        d = _RH_LOG.get(sy)
        if not d:
            continue
        o += ["=" * 60, f"COIN : {sy}", f"Data H1 : {_wib(d['first'])} s/d {_wib(d['last'])} ({d['n']} candle H1)", f"Total range : {len(d['log'])}", ""]
        for q, rg in enumerate(d['log'], 1):
            o += [f"Range : {q}", f"Candle range (M) : {_wib(rg['m'])}", f"Range atas (high M) : {rg['hi']:.8g}", f"Range bawah (low M) : {rg['lo']:.8g}", f"Candle inside (R) : {_wib(rg['r'])}"]
            o += [f"Kejadian : {e}" for e in rg['ev']] or ["Kejadian : (belum ada break sebelum data habis)"]
            o += [f"Akhir : {rg['end']}", ""]
    return '\n'.join(o).encode('utf-8')


def _rh_log_line(symbol, df, st, cands):
    if RH_STRATEGY != 'sweep':
        return (f"   ✅ {symbol}: {len(df):,} candle M5, {st['h1']:,} candle H1, range {st['rh_range']} (break terlalu cepat {st['rh_early']}, sweep sebelum break {st['rh_sweep']}, break salah arah {st['rh_wrongdir']}, break atas {st['rh_brk_up']}, bawah {st['rh_brk_down']}"
                + (f", tanpa FVG {st['rh_no_fvg']}" if RH_STRATEGY == 'fvg' else '') + f"), setup {st['rh_setups']}, batal {st['rh_cancel']}, tidak terisi {st['rh_nofill']}" + (f", tanpa MSS M5 {st['rh_nomss']} (tidak tersentuh {st['rh_nomss_touch']}, gugur SL H1 {st['rh_nomss_inv']}, gugur tertinggi {st['rh_nomss_high']}, data habis {st['rh_nomss_end']}; limit gugur sebelum terisi {st['rh_gugur_hi']}; percobaan lanjutan setelah SL {st['rh_follow']} (gugur tertinggi {st['rh_follow_high']}); MSS dilewati karena tanpa FVG/SL tidak valid {st['rh_m5_nofvg']}, MSS sudah terpakai {st['rh_m5_reused']})" if RH_M5_MSS else '') + f" -> {len(cands)} kandidat entry.")
    return (f"   ✅ {symbol}: {len(df):,} candle M5, {st['h1']:,} candle H1, range {st['rh_range']} (keluar range {st['rh_exit']}, break {st['rh_brk']}, wick dua sisi {st['rh_double']}), "
            f"setup sweep {st['rh_setups']} (dua arah {st['rh_both']}), batal {st['rh_cancel']}, tidak terisi {st['rh_nofill']} -> {len(cands)} kandidat entry.")


def _rh_chain(f):
    if RH_STRATEGY != 'sweep':
        return f"Range {f.get('rh_range', 0)} → break {f.get('rh_brk_up', 0) + f.get('rh_brk_down', 0)} (terlalu cepat {f.get('rh_early', 0)}) → setup {f.get('rh_setups', 0)} → batal {f.get('rh_cancel', 0)}, tidak terisi {f.get('rh_nofill', 0)} → entry"
    return f"Range {f.get('rh_range', 0)} → setup sweep {f.get('rh_setups', 0)} (dua arah {f.get('rh_both', 0)}) → batal {f.get('rh_cancel', 0)}, tidak terisi {f.get('rh_nofill', 0)} → entry"


def _rh_note():
    if RH_STRATEGY != 'sweep':
        return f"<div class='note'>Mode <b>range_h1</b> metode <b>{RH_STRATEGY}</b>: candle range + inside → <b>break</b> candle range (minimal {RH_MIN_CANDLES_BEFORE_BREAK} candle tidak boleh break) → "
    return "<div class='note'>Mode <b>range_h1</b> (candle H1): range dari candle sebelum inside → <b>sweep</b> sisi inside = bias → "


def rangeh1_process(symbol, m5df):
    if RH_STRATEGY != 'sweep':
        return rangeh1_break_process(symbol, m5df)
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64); H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float)
    h1 = build_h1(m5df)
    st = dict(rh_range=0, rh_exit=0, rh_brk=0, rh_double=0, rh_setups=0, rh_both=0, rh_expired=0, rh_cancel=0, rh_nofill=0, rh_open=0, rh_capped=0)
    setups, log = _rh_find(symbol, h1, st)
    Th, Hh, Lh, Ch = (h1[x].values for x in ('ts', 'high', 'low', 'close'))
    Th = Th.astype(np.int64); Hh = Hh.astype(float); Lh = Lh.astype(float); Ch = Ch.astype(float)
    ins = np.zeros(len(h1), dtype=bool)
    if RH_INSIDE_STRICT:
        ins[1:] = (Hh[1:] < Hh[:-1]) & (Lh[1:] > Lh[:-1])
    else:
        ins[1:] = (Hh[1:] <= Hh[:-1]) & (Lh[1:] >= Lh[:-1])
    ctx = dict(T=Th, C=Ch, H=Hh, L=Lh, ins=ins)
    cands = []
    for s in setups:
        _rh_sim(s, TS5, H5, L5, ctx)
        if s['status'] == 'batal':
            st['rh_cancel'] += 1; continue
        if s['status'] == 'nofill':
            st['rh_nofill'] += 1; continue
        if s['capped']:
            st['rh_capped'] += 1
        dist = abs(s['entry'] - s['sl']); rr = (abs(s['tp'] - s['entry']) / dist) if not RH_NOTP else 0.0
        why = s.get('why')
        if s['status'] == 'open':
            st['rh_open'] += 1; why = None
        rgs = s['rg']
        xp = s.get('exit_px')
        gross = None if why is None else (((s['entry'] - xp) if s['short'] else (xp - s['entry'])) / dist)
        cands.append(dict(symbol=symbol, sup=not s['short'], d='Short' if s['short'] else 'Long', mode='range_h1', entry=s['entry'], sl=s['sl'], tp=(None if RH_NOTP else s['tp']),
                          rr=rr, dist=dist, entry_ts=s['fill_ts'], exit_ts=(s.get('exit_ts') if why else None), exit_px=xp, why=why,
                          gross_r=gross, place_ts=s['place_ts'], n_rng=s.get('n_rng'), tp_px=s.get('tp_px'), tp_set_ts=s.get('tp_set_ts'), tp_m=s.get('tp_m'), tp_r=s.get('tp_r'),
                          new_m=s.get('new_m'), new_r=s.get('new_r'), m_ts=rgs['m'], r_ts=rgs['r'],
                          rg_hi=rgs['hi'], rg_lo=rgs['lo'], r_hi=rgs['rhi'], r_lo=rgs['rlo'], s_ts=s['k_ts'], s_hi=s['s_hi'], s_lo=s['s_lo'],
                          capped=s['capped'], two_way=(len(rgs['setups']) == 2), sl_pct=dist / s['entry'] * 100, tp_pct=(None if RH_NOTP else abs(s['tp'] - s['entry']) / s['entry'] * 100)))
    st['h1'] = len(h1)
    _RH_LOG[symbol] = dict(log=log, first=int(h1['ts'].iloc[0]) if len(h1) else None, last=int(h1['ts'].iloc[-1]) if len(h1) else None, n=len(h1))
    return cands, st


def _rh_block(k, tr):
    gross = tr['r'] + tr['fee_r']
    exit_lbl = {'TP': 'TP kena', 'SL': 'SL kena', 'RANGE': 'range baru terbentuk (ditutup di close candle inside)'}.get(tr['why'], tr['why'])
    o = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {gross:+.2f}R", f"Fee : {-tr['fee_r']:+.2f}R",
         f"Exit oleh : {exit_lbl}", f"Range ini dua arah : {'ya' if tr['two_way'] else 'tidak'}",
         f"Candle range (M) : {_wib(tr['m_ts'])}", f"Range atas (high M) : {tr['rg_hi']:.8g}", f"Range bawah (low M) : {tr['rg_lo']:.8g}",
         f"Candle inside (R) : {_wib(tr['r_ts'])}", f"Wick R : high {tr['r_hi']:.8g}, low {tr['r_lo']:.8g}",
         f"Candle sweep (S) sisi {'atas' if tr['d'] == 'Short' else 'bawah'} : {_wib(tr['s_ts'])}", f"Wick S : high {tr['s_hi']:.8g}, low {tr['s_lo']:.8g}",
         f"Limit dipasang (setelah S close) : {_wib(tr['place_ts'])}", f"Limit terisi (candle M5) : {_wib(tr['entry_ts'])}",
         f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}" + (' (dibatasi di ujung range)' if tr.get('capped') else '')]
    if not RH_NOTP:
        o += [f"TP : {tr['tp']:.8g}", f"Jarak SL : {tr['sl_pct']:.2f}%", f"Jarak TP : {tr['tp_pct']:.2f}%", f"RR rencana : 1:{tr['rr']:.2f}"]
    else:
        o += ['TP : tidak ada TP awal' if RH_EXIT_MODE == 'range_tp' else 'TP : tidak dipakai', f"Jarak SL : {tr['sl_pct']:.2f}%"]
        if RH_EXIT_MODE == 'range_tp':
            o.append(f"Range baru terbentuk selama posisi : {tr.get('n_rng', 0)}")
            if tr.get('tp_px') is not None:
                o += [f"TP aktif (wick inside {'bawah' if tr['d'] == 'Short' else 'atas'}) : {tr['tp_px']:.8g}", f"TP dipasang pada : {_wib(tr['tp_set_ts'])}",
                      f"Acuan TP range baru (M) : {_wib(tr['tp_m'])}", f"Acuan TP inside (R) : {_wib(tr['tp_r'])}"]
            else:
                o.append('TP aktif : belum ada (belum ada range baru saat SL kena)')
        elif tr.get('new_m') is not None:
            o += [f"Range baru (M) : {_wib(tr['new_m'])}", f"Range baru inside (R) : {_wib(tr['new_r'])}"]
    dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    o += [f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {tr['exit_px']:.8g}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]
    return o


def _rh_exit_lines(trs):
    """Rincian exit untuk ringkasan."""
    if NS_MODE == 'range_h1' and RH_STRATEGY != 'sweep':
        return _rhb_exit_lines(trs)
    if not RH_NOTP:
        return []
    rt = [t for t in trs if t.get('mode') == 'range_h1']
    if not rt:
        return []
    bs = [t for t in rt if t['why'] == 'SL']; bo = [t for t in rt if t['why'] != 'SL']
    hold = [(t['exit_ts'] - t['entry_ts']) / 3600000 for t in rt]
    lbl = 'TP di wick inside range baru' if RH_EXIT_MODE == 'range_tp' else 'range baru terbentuk (ditutup di close)'
    gr = lambda a: sum(t['r'] + t['fee_r'] for t in a)
    o = ["", "RINCIAN EXIT (tanpa TP awal)", f"Exit karena SL : {len(bs)} trade, total {sum(t['r'] for t in bs):.2f}R",
         f"Exit karena {lbl} : {len(bo)} trade, menang {sum(1 for t in bo if t['r'] > 0)}, kalah {sum(1 for t in bo if t['r'] <= 0)}, total {sum(t['r'] for t in bo):.2f}R (kotor {gr(bo):.2f}R)"]
    if RH_EXIT_MODE == 'range_tp':
        o += [f"Exit SL saat TP sudah terpasang : {sum(1 for t in bs if t.get('tp_px') is not None)} trade; sebelum ada range baru : {sum(1 for t in bs if t.get('tp_px') is None)} trade"]
    o += [f"Rata-rata lama posisi : {sum(hold) / len(hold):.1f} jam (terlama {max(hold):.1f} jam)",
          f"Hasil terbaik / terburuk : {max(t['r'] for t in rt):+.2f}R / {min(t['r'] for t in rt):+.2f}R", ""]
    return o


def _rh_struct_txt(only=None):
    if RH_STRATEGY != 'sweep':
        return _rhb_struct_txt(only)
    syms = [only] if only else list(_RH_LOG)
    o = ["RANGE CANDLE H1 - daftar range (inside candle) dan apa yang terjadi sesudahnya. Tanpa trade.",
         "Waktu = WIB, candle H1 ditulis jam BUKA-nya. Range = ujung wick candle M; inside = candle R sesudah M yang high-nya " + ("lebih rendah" if RH_INSIDE_STRICT else "tidak lebih tinggi") +
         " dan low-nya " + ("lebih tinggi" if RH_INSIDE_STRICT else "tidak lebih rendah") + " dari candle M.", ""]
    for sy in syms:
        d = _RH_LOG.get(sy)
        if not d:
            continue
        o += ["=" * 60, f"COIN : {sy}", f"Data H1 : {_wib(d['first'])} s/d {_wib(d['last'])} ({d['n']} candle H1)", f"Total range : {len(d['log'])}", ""]
        for q, rg in enumerate(d['log'], 1):
            o += [f"Range : {q}", f"Candle range (M) : {_wib(rg['m'])}", f"Range atas (high M) : {rg['hi']:.8g}", f"Range bawah (low M) : {rg['lo']:.8g}",
                  f"Candle inside (R) : {_wib(rg['r'])}", f"Wick R : high {rg['rhi']:.8g}, low {rg['rlo']:.8g}"]
            o += [f"Kejadian : {e}" for e in rg['ev']] or ["Kejadian : (tidak ada sweep/break sebelum pengamatan selesai)"]
            o += [f"Akhir : {rg['end']}", ""]
    return '\n'.join(o).encode('utf-8')


# ============================================================
# SMC SIMPLE (NS_MODE=smc_simple, DEFAULT)
# H1  : struktur = P lama DITEMBUS P baru lewat CLOSE (break, bukan sweep wick). Swing struktur = titik berlawanan DI ANTARA P lama dan P baru.
#       Swing di-break (close) = MSS -> bias langsung ganti.
# FVG : dicari di H1 dari ujung swing struktur saat ini sampai titik tertinggi (Short: terendah), searah bias, yang belum pernah tersentuh.
# M5  : gap FVG tersentuh -> cari struktur + MSS di M5 (struktur lawan bias, MSS = close menembus swing) -> entry MARKET di close candle MSS.
#       SL = ujung MSS (titik terekstrem dari P baru sampai candle MSS), TP = titik tertinggi (Short: terendah) sejak ujung swing struktur.
# ============================================================
SMC_H1_BREAK = os.environ.get('SMC_H1_BREAK', 'close').strip().lower()     # close (default) = P lama harus ditembus CLOSE | wick = wick cukup (sweep dianggap struktur)
SMC_M5_BREAK = os.environ.get('SMC_M5_BREAK', 'close').strip().lower()     # close (default) = struktur M5 juga harus break close | wick = P baru cukup menembus wick
SMC_TOUCH    = os.environ.get('SMC_TOUCH', 'wick').strip().lower()         # wick (default) = gap FVG tersentuh oleh wick M5 | body = harus BODY
SMC_SL_BUF   = float(os.environ.get('SMC_SL_BUFFER_PCT', '0'))            # buffer SL di luar ujung MSS (0.002 = 0.2%)
SMC_MIN_RR   = float(os.environ.get('SMC_MIN_RR', '1'))                   # RR minimal (default 1 = 1:1); 0 = tanpa syarat RR
SMC_FVG_PARTIAL = os.environ.get('SMC_FVG_PARTIAL', '1').strip() == '1'      # 1 (default) = tertutup sebagian masih boleh, sisa gap dipakai (100% = gugur) | 0 = FVG harus FRESH
SMC_FVG_PREV = os.environ.get('SMC_FVG_PREV', '1').strip() == '1'          # 1 (default) = FVG dari struktur sebelumnya juga boleh | 0 = hanya FVG dari struktur SAAT INI (dari swing struktur terakhir)
SMC_FVG_ZONE = os.environ.get('SMC_FVG_ZONE', '0').strip() == '1'          # 0 (default) = dari swing sampai tertinggi | 1 = FVG hanya yang SELURUH gap-nya di dalam zona P yang di-break: dari harga swing struktur sampai harga P lama yang di-break P terbaru
SMC_FVG_C23 = os.environ.get('SMC_FVG_C23', '0').strip() == '1'         # 0 (default, tidak dipakai) | 1 = candle ke-2 dan ke-3 FVG harus searah (bullish: close > open sendiri; bearish kebalikannya)
SMC_RR_MODE  = os.environ.get('SMC_RR_MODE', 'filter').strip().lower()     # filter (default) = RR di bawah SMC_MIN_RR -> trade dilewati | extend = TP DIPANJANGKAN sampai RR minimal (melebihi tertinggi)
SMC_FIB = float(os.environ.get('SMC_FIB', '0'))                       # Fibonacci: swing struktur = 100%, tertinggi = 0%; FVG hanya dipakai kalau SELURUH gap (sisa gap) berada di kedalaman >= SMC_FIB sampai 100%. 0 = tanpa Fibonacci
SMC_FVG_VOL = os.environ.get('SMC_FVG_VOL', '0').strip() == '1'             # 0 (default, tidak dipakai) | 1 = dalam satu struktur hanya FVG yang candle ke-2 nya bervolume terbesar (di antara candle ke-2 semua FVG struktur itu) yang dipakai | 0 = semua FVG
SMC_WAIT_FVG = os.environ.get('SMC_WAIT_FVG', '0').strip() == '1'          # 0 (default) = FVG tersentuh -> langsung cari MSS M5 | 1 = TUNGGU candle H1 terbaru membentuk FVG searah bias; pemicu = wick candle pertama FVG baru itu -> baru cari MSS M5
SMC_KEEP_ARMED = os.environ.get('SMC_KEEP_ARMED', '1').strip() == '1'      # 1 (default) = saat sudah monitoring M5 dan terjadi MSS H1, monitoring TIDAK gugur: lanjut sampai entry dengan bias sebelumnya | 0 = gugur
SMC_FVG_AFTER = os.environ.get('SMC_FVG_AFTER', '0').strip() == '1'        # 0 (default, tidak dipakai) | 1 = FVG hanya valid kalau titik tertinggi (Short: terendah) berada SESUDAH candle ke-3 FVG (candle 1/2/3 FVG tidak boleh jadi tertinggi)
SMC_LEGACY_MODE = os.environ.get('SMC_LEGACY', '2').strip()
SMC_LEGACY = SMC_LEGACY_MODE in ('1', '2')              # FVG bias lama saat MSS H1: 0 = dibuang | 1 = SEMUA FVG bias lama tetap dipakai (melawan bias baru, TP = titik ekstrem lama) | 2 (default) = hanya FVG dari 1 struktur sebelumnya (4 struktur -> FVG struktur 3; cuma MSS + 1 struktur -> FVG MSS)
SMC_HEDGE = os.environ.get('SMC_HEDGE', '1').strip() == '1'                # 1 (default) = MODE HEDGE: setup Long dan Short dipantau BERSAMAAN (satu pencarian M5 + satu posisi per arah), boleh entry bersamaan | 0 = satu setup/posisi dalam satu waktu
SMC_TRIG = os.environ.get('SMC_TRIG', 'gap').strip().lower()            # gap (default) = di tepi gap FVG | open2 = pemicu monitoring M5 di OPEN candle kedua FVG H1
SMC_BLOCK_FVG = os.environ.get('SMC_BLOCK_FVG', '1').strip() == '1'        # 1 (default) = sebelum entry, cek H1 dari titik tertinggi sampai candle H1 terakhir yang sudah close: ada FVG BERLAWANAN (Long: bearish) -> JANGAN entry | 0 = tanpa cek
SMC_BLOCK_MODE = os.environ.get('SMC_BLOCK_MODE', 'any').strip().lower()  # any (default) = FVG lawan di mana pun di rentang itu | path = hanya FVG lawan yang tepi jauhnya masih di depan harga entry (menghalangi jalan ke TP)
SMC_BLOCK_ACTION = os.environ.get('SMC_BLOCK_ACTION', 'reverse').strip().lower()   # reverse (default) = ada halangan FVG H1: batalkan entry, tunggu harga menyentuh gap FVG halangan -> monitoring M5 LAWAN arah, TP di gap FVG struktur yang lebih bawah | tp = tetap entry, TP di gap FVG halangan (fase MSS: TP di FVG bias/struktur sebelumnya) | skip = cukup jangan entry
SMC_PREV_TP = os.environ.get('SMC_PREV_TP', '0').strip() == '1'            # 0 (default, tidak dipakai; hanya untuk SMC_BLOCK_ACTION=tp) | 1 = entry fase MSS (bias baru): TP di gap FVG bias lama (struktur N-1, lalu yang lebih tinggi); tidak ada = jangan entry
SMC_MSS_PHASE_MAX = int(os.environ.get('SMC_MSS_PHASE_MAX', '1'))          # fase MSS = bias dimulai dari MSS dan baru punya <= N struktur
SMC_REUSE_FVG = os.environ.get('SMC_REUSE_FVG', '1').strip() == '1'        # 1 (default) = FVG yang sudah tersentuh tapi sisa gap-nya masih ada (termakan < 100%) tetap dipakai: jadi TP setup balikan, dan sisa gap bisa jadi pemicu M5 searah lagi (cek ulang halangan) | 0 = FVG tersentuh = habis terpakai
SMC_ONLY_REV = os.environ.get('SMC_ONLY_REV', '1').strip() == '1'          # 1 (default) = ENTRY HANYA dari setup balikan: setup searah biasa hanya dipakai untuk mendeteksi halangan FVG (kalau terhalang -> setup balikan), tidak pernah entry sendiri | 0 = setup biasa juga entry
SMC_ONLY_REV_PARENT_RR = os.environ.get('SMC_ONLY_REV_PARENT_RR', '0').strip() == '1'   # 0 (default) = syarat RR setup biasa tidak berlaku saat hanya-balikan | 1 = setup biasa harus lolos RR dulu baru bisa memicu setup balikan
SMC_SAMEDIR = os.environ.get('SMC_SAMEDIR', '1').strip() == '1'            # 1 (default) = setelah FVG biasa (mis. long) tersentuh, FVG SEARAH baru (long) yang terbentuk sesudahnya boleh entry biasa saat tersentuh (monitoring M5, TP di tertinggi; halangan dicek ulang) | 0 = mati
_SMC_LOG = {}


class _SmcChain:
    """Rantai struktur satu arah di 'ruang P': P = puncak (Hp), swing S = lembah (Lp). Arah sebaliknya = array dicerminkan (dikali -1).
    Struktur : P lama ditembus (close di atasnya; need_close) lalu P baru terkonfirmasi (fractal: kiri strict, kanan boleh sama; lebih tinggi dari P lama).
               Swing = titik terendah DI ANTARA P lama dan P baru (candle P sendiri tidak ikut).
    MSS      : close di bawah swing struktur terakhir."""
    def __init__(self, Hp, Lp, Cp, start=0, need_close=True, P=None, S=None, brk=None):
        self.Hp, self.Lp, self.Cp = Hp, Lp, Cp
        self.start = start; self.need_close = need_close
        self.P = P; self.S = S; self.brk = brk; self.structs = []
        self.s_first = S                      # swing paling awal rantai ini (FVG struktur sebelumnya masih boleh dipakai)
        self.p_first = P                      # P yang di-break struktur paling awal (batas atas zona FVG sebelum ada struktur)

    def step(self, i):
        Hp, Lp, Cp = self.Hp, self.Lp, self.Cp
        ev = []
        if self.S is not None and Cp[i] < self.S[1]:
            ev.append(('mss', i)); return ev
        j = i - 1
        frac = j >= max(self.start, 1) and Hp[j] > Hp[j - 1] and Hp[j] >= Hp[i]
        if self.P is None:
            if frac:
                self.P = (j, float(Hp[j])); ev.append(('p0', j))
            return ev
        P = self.P
        if frac and j >= P[0] + 2 and Hp[j] > P[1] and (not self.need_close or (self.brk is not None and j >= self.brk)):
            s_idx = P[0] + 1 + int(np.argmin(Lp[P[0] + 1:j]))
            st_ = dict(p_old=P, p_new=(j, float(Hp[j])), s=(s_idx, float(Lp[s_idx])), brk=self.brk, conf=i)
            self.structs.append(st_); self.S = st_['s']; self.P = st_['p_new']; self.brk = None
            if self.s_first is None:
                self.s_first = st_['s']; self.p_first = st_['p_old']
            ev.append(('struct', st_))
            if Cp[i] < self.S[1]:
                ev.append(('mss', i))
            return ev
        if self.need_close and self.brk is None and i > P[0] and Cp[i] > P[1]:
            self.brk = i; ev.append(('break', i))
        return ev


def _smc_flip(chain, i, Hn, Ln, Cn, need_close):
    """MSS di candle i: rantai baru di arah berlawanan. P awal = swing yang baru di-break (sudah ditembus close di candle i);
    swing sementara = titik terjauh dari swing itu sampai candle MSS (nanti diganti swing struktur pertama)."""
    s_idx = chain.S[0]
    k = s_idx + 1 + int(np.argmin(Ln[s_idx + 1:i + 1])) if i > s_idx else s_idx
    return _SmcChain(Hn, Ln, Cn, start=i, need_close=need_close, P=(s_idx, float(Hn[s_idx])), S=(k, float(Ln[k])), brk=i)


def smc_process(symbol, m5df):
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    O5 = m5df['open'].values.astype(float); H5 = m5df['high'].values.astype(float)
    L5 = m5df['low'].values.astype(float); C5 = m5df['close'].values.astype(float)
    n5 = len(TS5)
    h1 = build_h1(m5df)
    n = len(h1)
    st = dict(smc_struct=0, smc_break=0, smc_mss=0, smc_bias=0, smc_fvg_arm=0, smc_fvg_partial=0, smc_fvg_old=0, smc_cancel_top=0, smc_cancel_bias=0, smc_m5_struct=0, smc_m5_mss=0,
              smc_invalid=0, smc_extended=0, smc_keep_flip=0, smc_flip_entry=0, smc_same_arm=0, smc_same_entry=0, smc_norev_skip=0, smc_rem_new=0, smc_rem_retrig=0, smc_rev_tp_rem=0, smc_tp_top=0, smc_tp_obstacle=0, smc_tp_prev=0, smc_tp_none=0, smc_blocked=0, smc_rev_pending=0, smc_rev_cancel=0, smc_rev_arm=0, smc_rev_entry=0, smc_rev_none=0, smc_hedge_entry=0, smc_legacy_arm=0, smc_legacy_entry=0, smc_wait=0, smc_wait_new=0, smc_wait_cancel=0, smc_pending=0, smc_open=0, signal=0, h1=n)
    log = []
    _SMC_LOG[symbol] = dict(log=log, first=None, last=None, n=n)
    cands = []
    if n < 10:
        return cands, st
    T = h1['ts'].values.astype(np.int64)
    O, H, L, C = (h1[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    _SMC_LOG[symbol].update(first=int(T[0]), last=int(T[-1]))
    V = None
    _vc = next((c_ for c_ in ('vol', 'volume', 'Volume', 'turnover') if c_ in m5df.columns), None)
    if _vc is not None:
        V = (m5df.groupby((m5df['ts'] // H1_MS) * H1_MS)[_vc].sum()).reindex(T).fillna(0.0).values.astype(float)
    use_vol = SMC_FVG_VOL and V is not None
    A1 = {'L': (H, L, C, O), 'S': (-L, -H, -C, -O)}                 # array H1 di 'ruang bias' (Short = dicerminkan)
    A5 = {'L': (H5, L5, C5, O5), 'S': (-L5, -H5, -C5, -O5)}
    OPP = {'L': 'S', 'S': 'L'}
    need1 = SMC_H1_BREAK == 'close'; need5 = SMC_M5_BREAK == 'close'
    bias = None; chain = None
    chU = _SmcChain(*A1['L'][:3], start=0, need_close=need1)
    chD = _SmcChain(*A1['S'][:3], start=0, need_close=need1)
    binfo = {}
    consumed = set(); fvgs = []; top_h1 = None
    TC = T + H1_MS
    REVP = {'L': None, 'S': None}; prev = None; REM = {'L': [], 'S': []}; SAMEREF = {'L': None, 'S': None}
    ARM = {'L': None, 'S': None}; POS = {'L': None, 'S': None}; PEND = {'L': None, 'S': None}; finished = []; legacy = None

    def busy(d):
        if SMC_HEDGE:
            return POS[d] is not None or ARM[d] is not None or PEND[d] is not None or REVP[d] is not None
        return any(POS[x] is not None or ARM[x] is not None or PEND[x] is not None or REVP[x] is not None for x in 'LS')

    def make_armed(snap, t):
        bias_ = snap['bias']; Hb5_ = A5[bias_][0]; ob_ = OPP[bias_]
        a_s_ = int(np.searchsorted(TS5, snap['first_ts']))
        top_b_ = float(Hb5_[a_s_:t + 1].max()); top_k_ = a_s_ + int(np.argmax(Hb5_[a_s_:t + 1]))
        d_ = dict(snap); d_.update(t0=t, top_b=top_b_, top_ts=int(TS5[top_k_]), top_raw=sgn(bias_) * top_b_, ch=_SmcChain(A5[ob_][0], A5[ob_][1], A5[ob_][2], start=t, need_close=need5))
        return d_
    sgn = lambda b: 1.0 if b == 'L' else -1.0

    def build_fvgs(bias, chain, i, only_grp=None):
        out = []; top_h1 = None
        if bias is not None and chain.S is not None:
            Hb, Lb, Cb, Ob = A1[bias]
            base = chain.s_first if SMC_FVG_PREV else chain.S             # SMC_FVG_PREV=1: dari swing paling awal bias ini (FVG struktur sebelumnya juga boleh); 0: hanya dari swing struktur saat ini
            s_idx = base[0]
            top_idx = s_idx + int(np.argmax(Hb[s_idx:i + 1])); top_h1 = top_idx
            lowv = Lb if SMC_TOUCH == 'wick' else np.minimum(Ob, Cb)
            _ss = [s__['s'][0] for s__ in chain.structs]
            best = {}; cnt = {}
            if use_vol:                                                   # FVG dengan volume candle ke-2 terbesar per struktur
                for c1 in range(s_idx, ((i - 1) if SMC_FVG_ZONE else top_idx)):
                    c3 = c1 + 2
                    if c3 > i:
                        break
                    if Lb[c3] > Hb[c1] and not (SMC_FVG_C23 and not (Cb[c1 + 1] > Ob[c1 + 1] and Cb[c3] > Ob[c3])) and not (SMC_FVG_AFTER and top_idx <= c3):
                        gp = sum(1 for x_ in _ss if x_ <= c1)
                        cnt[gp] = cnt.get(gp, 0) + 1
                        if gp not in best or V[c1 + 1] > V[best[gp]]:
                            best[gp] = c1 + 1
            c1_end = (i - 1) if SMC_FVG_ZONE else top_idx                 # mode zona: tidak dibatasi sampai tertinggi
            for c1 in range(s_idx, c1_end):                               # mode lama: candle tengah (c2) harus <= candle tertinggi
                c3 = c1 + 2
                if c3 > i:
                    break
                if Lb[c3] > Hb[c1]:
                    if SMC_FVG_C23 and not (Cb[c1 + 1] > Ob[c1 + 1] and Cb[c3] > Ob[c3]):
                        continue                                      # candle 2 dan 3 harus sama-sama searah FVG
                    if SMC_FVG_AFTER and top_idx <= c3:
                        continue                                      # salah satu candle FVG adalah tertinggi / belum ada candle sesudahnya yang jadi tertinggi -> gap mudah tersentuh, tidak valid
                    gtop0 = float(Lb[c3]); gbot = float(Hb[c1]); gtop = gtop0
                    if top_idx > c3:                                      # candle ke-4 sesudah FVG sampai tertinggi: menutup gap sebagian
                        mn = float(lowv[c3 + 1:top_idx + 1].min())
                        if mn <= gbot:
                            continue                                      # tertutup 100% -> gugur
                        if not SMC_FVG_PARTIAL and mn <= gtop0:
                            continue                                      # FVG harus fresh: tersentuh sebelum titik tertinggi = tidak dipakai
                        gtop = min(gtop0, mn)                             # sisa gap = bagian yang belum tertutup
                    trig_lvl = float(Ob[c1 + 1]) if SMC_TRIG == 'open2' else gtop   # level pemicu: open candle kedua FVG (open2) atau tepi gap (gap)
                    p0 = max(c3, top_idx) + 1                             # sesudah titik tertinggi: sentuh level pemicu = sudah dipakai
                    if p0 <= i and (lowv[p0:i + 1] <= trig_lvl).any():
                        continue
                    grp = sum(1 for x_ in _ss if x_ <= c1)
                    if only_grp is not None and grp != only_grp:
                        continue                                          # FVG bias lama: hanya dari 1 struktur sebelumnya
                    if use_vol and best.get(grp) != c1 + 1:
                        continue                                          # bukan FVG dengan volume candle ke-2 terbesar di strukturnya
                    sw = base; pref = chain.p_first if SMC_FVG_PREV else (chain.structs[-1]['p_old'] if chain.structs else chain.p_first)
                    for s__ in chain.structs:
                        if s__['s'][0] <= c1 and s__['s'][0] >= sw[0]:
                            sw = s__['s']; pref = s__['p_old']
                    if SMC_FVG_ZONE and not (gbot >= sw[1] and gtop0 <= pref[1]):
                        continue                                          # gap harus seluruhnya di dalam zona: swing struktur .. P yang di-break
                    fib_t = float(Hb[top_idx]); fib_den = fib_t - sw[1]
                    if fib_den <= 0:
                        continue
                    d_top = (fib_t - gtop) / fib_den; d_bot = (fib_t - gbot) / fib_den
                    if SMC_FIB > 0 and d_top < SMC_FIB:
                        continue                                          # gap harus seluruhnya di kedalaman SMC_FIB..100% (bawah level 50% untuk Long)
                    key = (int(T[c1]), bias)
                    if key in consumed:
                        continue
                    out.append(dict(c1=c1, c3=c3, top=trig_lvl, gtop=gtop, top0=gtop0, bot=gbot, fill=(gtop0 - gtop) / (gtop0 - gbot), nst=sum(1 for s__ in chain.structs if s__['s'][0] <= c1),
                                     nall=len(chain.structs), d_top=d_top, d_bot=d_bot, c2vol=(float(V[c1 + 1]) if V is not None else None), ngrp=cnt.get(grp, 0), fib_sw=(int(T[sw[0]]), sw[1]), fib_top=(int(T[top_idx]), fib_t), zone_p=(int(T[pref[0]]), pref[1]), avail=int(T[c3]) + H1_MS, key=key))
        return out, top_h1

    def pick_tp(ar, entry, t, ts_t):
        """Tentukan TP saat MSS M5 siap entry. Kandidat: gap FVG H1 penghalang (FVG lawan antara tertinggi dan sekarang) dan,
        di fase MSS bias baru, gap FVG bias sebelumnya (struktur N-1, lalu yang lebih tinggi). Terdekat di depan harga dipakai.
        Return (tp_raw, sumber, info) atau None (fase MSS tapi tidak ada target sama sekali -> jangan entry)."""
        bias_ = ar['bias']; sgp = 1.0 if bias_ == 'L' else -1.0; eb = sgp * entry
        Hb1 = A1[bias_][0]; Hb5 = A5[bias_][0]
        hl = int(np.searchsorted(TC, ts_t + M5_MS, side='right')) - 1
        m5a = min(int(np.searchsorted(TS5, TC[hl])) if hl >= 0 else 0, t)
        hi5 = float(Hb5[m5a:t + 1].max())
        cands = []
        if SMC_BLOCK_FVG and hl >= 2:
            top_h = int(np.searchsorted(T, ar['top_ts'], side='right')) - 1
            Ho, Lo = A1[OPP[bias_]][0], A1[OPP[bias_]][1]
            for c_ in range(max(top_h, 0), hl - 1):
                if Lo[c_ + 2] > Ho[c_]:
                    edge_b = -float(Lo[c_ + 2])
                    if edge_b > eb and (c_ + 2 >= hl or float(Hb1[c_ + 3:hl + 1].max()) < edge_b) and hi5 < edge_b:
                        cands.append((edge_b - eb, sgp * edge_b, 'obstacle', dict(c=(int(T[c_]), int(T[c_ + 1]), int(T[c_ + 2])), gap=(sgp * edge_b, sgp * (-float(Ho[c_]))), grp=None)))
        mssphase = (SMC_PREV_TP and prev is not None and not ar.get('legacy') and not ar.get('flip') and not ar.get('rev') and ar['binfo'].get('kind') == 'mss'
                    and ar['fvg_x']['nall'] <= SMC_MSS_PHASE_MAX)
        if mssphase:
            pf, _ = build_fvgs(prev['bias'], prev['chain'], hl)
            nprev = len(prev['chain'].structs); sgq = sgn(prev['bias'])
            for g_ in range(max(nprev - 1, 1), -1, -1):
                best = None
                for f_ in pf:
                    if f_['nst'] != g_:
                        continue
                    raw = sgq * f_['gtop']; eb_t = sgp * raw
                    if eb_t > eb and hi5 < eb_t and (best is None or eb_t < best[0]):
                        best = (eb_t, raw, f_)
                if best is not None:
                    f_ = best[2]
                    cands.append((best[0] - eb, best[1], 'prev', dict(c=(int(T[f_['c1']]), int(T[f_['c1'] + 1]), int(T[f_['c3']])), gap=(sgq * f_['gtop'], sgq * f_['bot']), grp=g_, nprev=nprev)))
                    break
        if cands:
            c_ = min(cands, key=lambda x: x[0])
            return c_[1], c_[2], c_[3]
        if mssphase:
            return None
        return ar['top_raw'], 'top', None

    def start_trigger(gb, ch_, binfo_, lgflip, trig, t, ts_t, just, retrig=False):
        s_ts = int(T[ch_.S[0]])
        sg_ = sgn(gb)
        hs_ = ch_.structs[-1] if ch_.structs else None
        h1s_ = None if hs_ is None else dict(p_old=(int(T[hs_['p_old'][0]]), sg_ * hs_['p_old'][1]), p_new=(int(T[hs_['p_new'][0]]), sg_ * hs_['p_new'][1]),
                                            s=(int(T[hs_['s'][0]]), sg_ * hs_['s'][1]), brk=(int(T[hs_['brk']]) if hs_['brk'] is not None else None), conf=int(T[hs_['conf']]) + H1_MS)
        same = bool(SMC_SAMEDIR and not lgflip and SAMEREF[gb] is not None and trig['avail'] > SAMEREF[gb]['ts'] and SAMEREF[gb]['bt'] == binfo_.get('t'))
        same_prev = SAMEREF[gb]['ts'] if same else None
        SAMEREF[gb] = dict(ts=ts_t, bt=binfo_.get('t'))
        fill_ = trig['fill'] if not retrig else ((1.0 - (trig['gtop'] - trig['bot']) / (trig['orig_gtop'] - trig['bot'])) if trig['orig_gtop'] > trig['bot'] else 0.0)
        snap = dict(bias=gb, trig=trig, h1_swing=(s_ts, sg_ * ch_.S[1]), first_ts=int(T[ch_.s_first[0]] if SMC_FVG_PREV else T[ch_.S[0]]), h1_struct=h1s_,
                    binfo=dict(binfo_), touch_ts=ts_t, legacy=(dict(lgflip) if lgflip else None), retrig=retrig, same=same, same_prev=same_prev,
                    fvg=(int(T[trig['c1']]), int(T[trig['c1'] + 1]), int(T[trig['c3']]), sg_ * trig['bot'], sg_ * trig['gtop']),
                    fvg_x=dict(trig_lvl=sg_ * trig['top'], top0=sg_ * trig['top0'], fill=fill_, nst=trig['nst'], nall=trig['nall'], d_top=trig['d_top'], d_bot=trig['d_bot'], c2vol=trig['c2vol'], ngrp=trig['ngrp'],
                               zone_p=(trig['zone_p'][0], sg_ * trig['zone_p'][1]), fib_sw=(trig['fib_sw'][0], sg_ * trig['fib_sw'][1]), fib_top=(trig['fib_top'][0], sg_ * trig['fib_top'][1])))
        st['smc_fvg_partial'] += 1 if fill_ > 0 else 0
        st['smc_fvg_old'] += 1 if trig['nst'] < trig['nall'] else 0
        if SMC_WAIT_FVG:
            PEND[gb] = dict(snap=snap, bias=gb, stage=1, touch_h1=int(np.searchsorted(T, ts_t, side='right')) - 1)
            st['smc_wait'] += 1
        else:
            ARM[gb] = make_armed(snap, t)
            st['smc_fvg_arm'] += 1; just[gb] = True
            st['smc_legacy_arm'] += 1 if lgflip else 0
            st['smc_same_arm'] += 1 if same else 0

    def make_rev_armed(rev, t, ts_t):
        par = rev['parent']; d2 = rev['dir']; ob = OPP[d2]
        new = dict(par)
        for k_ in ('flip', 'legacy', 'new_fvg', 'touch2_ts'):
            new.pop(k_, None)
        new.update(bias=d2, t0=t, top_b=rev['tp_b'], top_raw=rev['tp_raw'], top_ts=rev['tp_ts'], touch_ts=ts_t, rev=dict(rev['info'], touch_ts=ts_t),
                   ch=_SmcChain(A5[ob][0], A5[ob][1], A5[ob][2], start=t, need_close=need5))
        return new

    def apply_events(evs, i):
        nonlocal bias, chain, binfo, legacy, prev
        for e in evs:
            sg = sgn(bias)
            if e[0] == 'struct':
                s_ = e[1]; st['smc_struct'] += 1
                log.append(dict(type='struktur', t=int(T[i]) + H1_MS, bias=bias, p_old=(int(T[s_['p_old'][0]]), sg * s_['p_old'][1]), p_new=(int(T[s_['p_new'][0]]), sg * s_['p_new'][1]),
                                s=(int(T[s_['s'][0]]), sg * s_['s'][1]), brk=(int(T[s_['brk']]) if s_['brk'] is not None else None), brk_close=(sg * float(A1[bias][2][s_['brk']]) if s_['brk'] is not None else None)))
            elif e[0] == 'break':
                st['smc_break'] += 1
                log.append(dict(type='break', t=int(T[i]) + H1_MS, bias=bias, p=(int(T[chain.P[0]]), sg * chain.P[1]), close=sg * float(A1[bias][2][i]), cts=int(T[i])))
            elif e[0] == 'mss':
                st['smc_mss'] += 1; st['smc_bias'] += 1
                nb = OPP[bias]; Hn, Ln, Cn, _ = A1[nb]
                s_idx, s_px = chain.S
                prev = dict(bias=bias, chain=chain, flip_i=i)             # bias/rantai sebelumnya: sumber FVG target TP untuk fase MSS
                if SMC_LEGACY:
                    legacy = dict(bias=bias, chain=chain, flip_i=i, grp=((0 if len(chain.structs) == 0 else max(len(chain.structs) - 1, 1)) if SMC_LEGACY_MODE == '2' else None), binfo=dict(binfo), flip=dict(t=int(T[i]) + H1_MS, new=nb, s=(int(T[s_idx]), sg * s_px), close=sg * float(A1[bias][2][i])))
                log.append(dict(type='mss', t=int(T[i]) + H1_MS, old=bias, new=nb, s=(int(T[s_idx]), sg * s_px), close=sg * float(A1[bias][2][i]), cts=int(T[i])))
                binfo = dict(kind='mss', t=int(T[i]) + H1_MS, s=(int(T[s_idx]), sg * s_px), close=sg * float(A1[bias][2][i]), cts=int(T[i]))
                for d_ in 'LS':
                    if ARM[d_] is not None:
                        if SMC_KEEP_ARMED:
                            ARM[d_]['flip'] = dict(t=int(T[i]) + H1_MS, new=nb, s=(int(T[s_idx]), sg * s_px), close=sg * float(A1[bias][2][i])); st['smc_keep_flip'] += 1
                        else:
                            st['smc_cancel_bias'] += 1; ARM[d_] = None
                    if PEND[d_] is not None:
                        st['smc_wait_cancel'] += 1; PEND[d_] = None
                chain = _smc_flip(chain, i, Hn, Ln, Cn, need1); bias = nb
                return

    for i in range(n):
        # ---------------- update H1 saat candle i close ----------------
        if bias is None:
            for b_, ch_ in (('L', chU), ('S', chD)):
                evs = ch_.step(i)
                if bias is None and any(e_[0] == 'struct' for e_ in evs):
                    bias = b_; chain = ch_; st['smc_bias'] += 1
                    binfo = dict(kind='struktur', t=int(T[i]) + H1_MS)
                    apply_events(evs, i)
        else:
            apply_events(chain.step(i), i)
        # ---------------- bangun daftar FVG (searah bias, belum tersentuh) ----------------
        fvgs, top_h1 = build_fvgs(bias, chain, i) if bias is not None else ([], None)
        lg_fvgs = []
        if legacy is not None:                                        # FVG dari bias sebelumnya (MSS H1) masih dipakai sampai harga mencapai titik ekstrem lamanya
            _lf, _lt = build_fvgs(legacy['bias'], legacy['chain'], i, only_grp=legacy['grp'])
            if _lt is not None and _lt > legacy['flip_i']:
                legacy = None
            else:
                lg_fvgs = _lf
        for d_ in 'LS':
            pend = PEND[d_]
            if pend is not None and pend['stage'] == 1 and bias == pend['bias']:      # FVG searah baru terbentuk di candle H1 terbaru (sesudah FVG pertama tersentuh)
                Hb, Lb, Cb, Ob = A1[bias]; c1n = i - 2
                if c1n >= max(pend['touch_h1'], 0) and Lb[i] > Hb[c1n]:
                    sg_ = sgn(bias)
                    pend.update(stage=2, level=float(Hb[c1n]), avail2=int(T[i]) + H1_MS, new_fvg=(int(T[c1n]), int(T[c1n + 1]), int(T[i]), sg_ * float(Hb[c1n]), sg_ * float(Lb[i])))
                    st['smc_wait_new'] += 1
        # ---------------- M5 selama jam berikutnya ----------------
        a = int(np.searchsorted(TS5, T[i] + H1_MS))
        b = int(np.searchsorted(TS5, T[i + 1] + H1_MS)) if i + 1 < n else n5
        for t in range(a, b):
            ts_t = int(TS5[t])
            just = {'L': False, 'S': False}
            for d in 'LS':                                                # 1) posisi terbuka per arah: SL dulu, lalu TP
                pos = POS[d]
                if pos is not None:
                    sh = pos['short']
                    hit_sl = (H5[t] >= pos['sl']) if sh else (L5[t] <= pos['sl'])
                    hit_tp = (L5[t] <= pos['tp']) if sh else (H5[t] >= pos['tp'])
                    if hit_sl or hit_tp:
                        pos.update(why=('SL' if hit_sl else 'TP'), exit_px=(pos['sl'] if hit_sl else pos['tp']), exit_ts=ts_t + M5_MS)
                        finished.append(pos); POS[d] = None
            for gb_ in 'LS':                                              # 2a) sisa gap FVG yang sudah pernah tersentuh: makin dalam = makin habis; harga sudah menjauh lalu menyentuh lagi = pemicu ulang
                if not REM[gb_]:
                    continue
                Hb5, Lb5, Cb5, Ob5 = A5[gb_]
                lowref = Lb5[t] if SMC_TOUCH == 'wick' else min(Ob5[t], Cb5[t])
                keep = []
                for r in REM[gb_]:
                    if r['away'] and lowref <= r['top']:
                        if not busy(gb_):
                            st['smc_rem_retrig'] += 1
                            start_trigger(gb_, r['ctx']['ch'], r['ctx']['binfo'], r['ctx']['lg'], dict(r), t, ts_t, just, retrig=True)
                        r['away'] = False
                    if not r['away']:
                        if lowref < r['top']:
                            r['top'] = float(lowref); r['gtop'] = min(r['gtop'], float(lowref))
                        if lowref <= r['bot']:
                            continue                                      # sisa gap habis (tertutup 100%)
                        if lowref > r['top']:
                            r['away'] = True
                    keep.append(r)
                REM[gb_] = keep[-30:]
            for gb, is_lg in ((bias, False), ((legacy['bias'] if legacy is not None else None), True)):    # 2) gap FVG tersentuh (bias sekarang, lalu FVG bias sebelumnya) -> terpakai; kalau arahnya menganggur -> mulai cari struktur/MSS M5
                gl = lg_fvgs if is_lg else fvgs
                if gb is None or not gl:
                    continue
                ch_ = legacy['chain'] if is_lg else chain
                Hb5, Lb5, Cb5, Ob5 = A5[gb]
                lowref = Lb5[t] if SMC_TOUCH == 'wick' else min(Ob5[t], Cb5[t])
                touched = [f for f in gl if ts_t >= f['avail'] and lowref <= f['top']]
                if touched:
                    for f in touched:
                        consumed.add(f['key'])
                        if SMC_REUSE_FVG and lowref > f['bot']:           # belum tertutup 100% -> sisa gap disimpan (top = kedalaman yang sudah tercapai)
                            REM[gb].append(dict(f, top=min(f['top'], float(lowref)), gtop=min(f['gtop'], float(lowref)), orig_gtop=f['gtop'], away=False,
                                                ctx=dict(ch=ch_, binfo=dict(legacy['binfo'] if is_lg else binfo), lg=(dict(legacy['flip']) if is_lg else None))))
                            st['smc_rem_new'] += 1
                    if is_lg:
                        lg_fvgs = [f for f in lg_fvgs if f not in touched]
                    else:
                        fvgs = [f for f in fvgs if f not in touched]
                    if not busy(gb):
                        trig = max(touched, key=lambda f: f['top'])
                        start_trigger(gb, ch_, (legacy['binfo'] if is_lg else binfo), (legacy['flip'] if is_lg else None), trig, t, ts_t, just, retrig=False)
            for d in 'LS':                                                # setup balikan: gap FVG halangan tersentuh -> monitoring M5 melawan arah, TP di gap FVG struktur bawah
                rev = REVP[d]
                if rev is None:
                    continue
                Hb5r, Lb5r = A5[d][0], A5[d][1]
                if Hb5r[t] >= rev['tp_b']:
                    st['smc_rev_cancel'] += 1; REVP[d] = None; continue   # harga sudah mencapai TP (gap FVG bawah) sebelum halangan tersentuh -> gugur
                if POS[d] is None and ARM[d] is None and ts_t >= rev['avail'] and Lb5r[t] <= rev['obs_top']:
                    ARM[d] = make_rev_armed(rev, t, ts_t); REVP[d] = None; st['smc_rev_arm'] += 1; just[d] = True
            for d in 'LS':                                                # pemicu: wick candle pertama FVG baru tersentuh -> mulai cari struktur + MSS M5
                pend = PEND[d]
                if pend is not None and pend['stage'] == 2 and POS[d] is None and ARM[d] is None:
                    if ts_t >= pend['avail2'] and A5[pend['bias']][1][t] <= pend['level']:
                        ARM[d] = make_armed(pend['snap'], t); ARM[d]['new_fvg'] = pend['new_fvg']; ARM[d]['touch2_ts'] = ts_t
                        st['smc_legacy_arm'] += 1 if ARM[d].get('legacy') else 0
                        PEND[d] = None; st['smc_fvg_arm'] += 1; just[d] = True
            for d in 'LS':                                                # 3) cari struktur + MSS di M5 (per arah)
                ar = ARM[d]
                if ar is None:
                    continue
                Hb5 = A5[ar['bias']][0]
                if not just[d] and Hb5[t] >= ar['top_b']:
                    st['smc_cancel_top'] += 1; ARM[d] = None; continue    # harga kembali ke titik tertinggi sebelum MSS -> setup gugur
                for e in ar['ch'].step(t):
                    if e[0] == 'struct':
                        st['smc_m5_struct'] += 1
                    elif e[0] == 'mss':
                        st['smc_m5_mss'] += 1
                        short = ar['bias'] == 'S'; ch_ = ar['ch']; last = ch_.structs[-1]; new_idx = last['p_new'][0]
                        sl = float(H5[new_idx:t + 1].max()) * (1 + SMC_SL_BUF) if short else float(L5[new_idx:t + 1].min()) * (1 - SMC_SL_BUF)
                        entry = float(C5[t]); tp = ar['top_raw']; tp_src = 'top'; tp_info = None
                        if SMC_BLOCK_ACTION == 'tp' and not ar.get('rev'):
                            pk = pick_tp(ar, entry, t, ts_t)
                            if pk is None:
                                st['smc_tp_none'] += 1; ARM[d] = None; break   # fase MSS tapi tidak ada FVG target -> jangan entry
                            tp, tp_src, tp_info = pk
                            st['smc_tp_' + tp_src] += 1
                        ok = (tp < entry < sl) if short else (sl < entry < tp)
                        rr = abs(tp - entry) / abs(entry - sl) if ok else 0.0
                        tp_orig = tp; extended = False
                        if ok and rr < SMC_MIN_RR and SMC_RR_MODE == 'extend' and not ar.get('rev') and tp_src == 'top':     # TP dipanjangkan melewati titik tertinggi sampai RR minimal
                            tp = entry - SMC_MIN_RR * abs(entry - sl) if short else entry + SMC_MIN_RR * abs(entry - sl)
                            rr = SMC_MIN_RR; extended = True; st['smc_extended'] += 1
                        bypass_rr = SMC_ONLY_REV and SMC_BLOCK_ACTION == 'reverse' and not ar.get('rev') and not ar.get('same') and not SMC_ONLY_REV_PARENT_RR
                        if (not ok or rr < SMC_MIN_RR) and not bypass_rr:
                            st['smc_invalid'] += 1; ARM[d] = None; break   # TP/SL tidak valid atau RR kurang -> lewati, tunggu FVG berikutnya
                        if SMC_BLOCK_FVG and SMC_BLOCK_ACTION != 'tp' and not ar.get('rev'):             # halangan FVG H1: dari titik tertinggi sampai candle H1 terakhir yang sudah close
                            top_h = int(np.searchsorted(T, ar['top_ts'], side='right')) - 1
                            hl = int(np.searchsorted(TC, ts_t + M5_MS, side='right')) - 1
                            Ho, Lo = A1[OPP[ar['bias']]][0], A1[OPP[ar['bias']]][1]
                            sgp = 1.0 if ar['bias'] == 'L' else -1.0
                            eb = sgp * entry
                            blocked = False; obs_c = []
                            m5a = min(int(np.searchsorted(TS5, TC[hl])) if hl >= 0 else 0, t)   # candle M5 sesudah candle H1 terakhir yang close (minimal candle MSS sendiri)
                            Hbx = A1[ar['bias']][0]; hi5x = float(A5[ar['bias']][0][m5a:t + 1].max())
                            for c_ in range(max(top_h, 0), hl - 1):
                                if Lo[c_ + 2] > Ho[c_]:
                                    if ar.get('retrig') or ar.get('same'):  # cek ulang (pemicu ulang sisa gap): hanya halangan yang masih terbuka, di depan harga, belum tertutup 100%
                                        far_b = -float(Ho[c_])
                                        if far_b > eb and (c_ + 2 >= hl or float(Hbx[c_ + 3:hl + 1].max()) < far_b) and hi5x < far_b:
                                            blocked = True
                                    elif SMC_BLOCK_MODE != 'path' or -Ho[c_] > eb:
                                        blocked = True
                                    top_o = float(Lo[c_ + 2])               # kandidat FVG halangan untuk setup balikan: di atas harga sekarang (ruang lawan) dan belum tersentuh
                                    if top_o < -eb and (c_ + 2 >= hl or float(Lo[c_ + 3:hl + 1].min()) > top_o) and float(A5[OPP[ar['bias']]][1][m5a:t + 1].min()) > top_o:
                                        obs_c.append((top_o, c_))
                            if blocked:
                                st['smc_blocked'] += 1
                                d2 = OPP[ar['bias']]; sg2 = sgn(d2); made = False
                                if SMC_BLOCK_ACTION == 'reverse' and obs_c and REVP[d2] is None and not (POS[d2] is not None or ARM[d2] is not None):
                                    top_o, c_ = max(obs_c)                 # halangan terdekat di depan harga
                                    trig0 = ar['trig']['top']
                                    if SMC_REUSE_FVG:                                # FVG struktur termasuk yang sudah termakan sebagian: TP di tepi sisa gap yang masih tersedia
                                        pool = [dict(f_, rem=True) for f_ in REM[ar['bias']] if f_['top'] < eb and f_['top'] > f_['bot']] + [f_ for f_ in (fvgs + lg_fvgs) if f_['key'][1] == ar['bias'] and f_['top'] < eb]
                                    else:
                                        pool = [f_ for f_ in (fvgs + lg_fvgs) if f_['key'][1] == ar['bias'] and f_['top'] < trig0]
                                    if pool:
                                        f2 = max(pool, key=lambda f_: f_['top'])     # sisa/FVG struktur terdekat di bawah harga (searah setup awal)
                                        tp_raw = sgp * f2['top']
                                        fill2 = (1.0 - (f2['gtop'] - f2['bot']) / (f2['orig_gtop'] - f2['bot'])) if f2.get('rem') and f2['orig_gtop'] > f2['bot'] else 0.0
                                        st['smc_rev_tp_rem'] += 1 if f2.get('rem') else 0
                                        REVP[d2] = dict(parent=ar, dir=d2, obs_top=top_o, avail=int(T[c_ + 2]) + H1_MS, tp_raw=tp_raw, tp_b=sg2 * tp_raw, tp_ts=int(T[f2['c3']]),
                                                        info=dict(parent_dir=ar['bias'], parent_touch_ts=ar['touch_ts'], obs=(int(T[c_]), int(T[c_ + 1]), int(T[c_ + 2]), sg2 * float(Ho[c_]), sg2 * top_o, sg2 * top_o),
                                                                  tp=(int(T[f2['c1']]), int(T[f2['c1'] + 1]), int(T[f2['c3']]), sgp * f2['bot'], sgp * f2['gtop'], tp_raw, fill2)))
                                        st['smc_rev_pending'] += 1; made = True
                                if SMC_BLOCK_ACTION == 'reverse' and not made:
                                    st['smc_rev_none'] += 1
                                ARM[d] = None; break                       # ada FVG lawan di H1 -> jangan entry searah
                        if SMC_ONLY_REV and SMC_BLOCK_ACTION == 'reverse' and not ar.get('rev') and not ar.get('same'):
                            st['smc_norev_skip'] += 1; ARM[d] = None; break     # hanya-balikan: setup searah tanpa halangan tidak entry
                        st['smc_flip_entry'] += 1 if ar.get('flip') else 0
                        st['smc_legacy_entry'] += 1 if ar.get('legacy') else 0
                        st['smc_rev_entry'] += 1 if ar.get('rev') else 0
                        st['smc_same_entry'] += 1 if ar.get('same') else 0
                        sg5 = 1.0 if short else -1.0                   # rantai M5 memakai array dicerminkan terhadap bias -> kembalikan ke harga asli
                        m5s = [dict(p_old=(int(TS5[s_['p_old'][0]]), sg5 * s_['p_old'][1]), p_new=(int(TS5[s_['p_new'][0]]), sg5 * s_['p_new'][1]),
                                    s=(int(TS5[s_['s'][0]]), sg5 * s_['s'][1]), brk=(int(TS5[s_['brk']]) if s_['brk'] is not None else None)) for s_ in ch_.structs]
                        newpos = dict(short=short, entry=entry, sl=sl, tp=tp, tp_src=tp_src, tp_info=tp_info, tp_orig=tp_orig, extended=extended, rr=rr, fill_ts=ts_t + M5_MS, mss_ts=ts_t, mss_close=entry, sl_ts=None, armed=ar, m5=m5s, new_idx_ts=int(TS5[new_idx]))
                        k_sl = new_idx + int(np.argmax(H5[new_idx:t + 1]) if short else np.argmin(L5[new_idx:t + 1])); newpos['sl_ts'] = int(TS5[k_sl])
                        other = 'S' if d == 'L' else 'L'
                        newpos['hedge'] = bool(SMC_HEDGE and POS[other] is not None)      # entry saat arah lawan masih punya posisi terbuka
                        POS[d] = newpos; st['smc_hedge_entry'] += 1 if newpos['hedge'] else 0
                        ARM[d] = None; break
    # ---------------- akhir data ----------------
    for d in 'LS':
        if ARM[d] is not None or PEND[d] is not None or REVP[d] is not None:
            st['smc_pending'] += 1
        if POS[d] is not None:
            POS[d].update(why=None, exit_px=None, exit_ts=None); finished.append(POS[d]); st['smc_open'] += 1
    for p_ in finished:
        dist = abs(p_['entry'] - p_['sl']); short = p_['short']; why = p_['why']; xp = p_.get('exit_px')
        gross = None if why is None else (((p_['entry'] - xp) if short else (xp - p_['entry'])) / dist)
        st['signal'] += 1
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='smc', entry=p_['entry'], sl=p_['sl'], tp=p_['tp'], rr=p_['rr'], dist=dist,
                          entry_ts=p_['fill_ts'], exit_ts=p_.get('exit_ts'), exit_px=xp, why=why, gross_r=gross, place_ts=p_['fill_ts'],
                          sl_pct=dist / p_['entry'] * 100, tp_pct=abs(p_['tp'] - p_['entry']) / p_['entry'] * 100, smc=p_))
    cands.sort(key=lambda x: x['entry_ts'])
    return cands, st


def _smc_block(k, tr):
    g = lambda v: f"{v:.8g}"
    p = tr['smc']; ar = p['armed']; short = tr['d'] == 'Short'; bi = ar['binfo']
    gross = tr['r'] + tr['fee_r']
    o = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {gross:+.2f}R", f"Fee : {-tr['fee_r']:+.2f}R",
         f"Exit oleh : {tr['why']} kena"]
    n0 = len(o)
    if bi.get('kind') == 'mss':
        o += [f"1. Bias H1 : {tr['d']} (MSS: swing {g(bi['s'][1])} ({_wib(bi['s'][0])}) di-break close {g(bi['close'])} pada candle {_wib(bi['cts'])})"]
    else:
        o += [f"1. Bias H1 : {tr['d']} (dari struktur pertama, terkonfirmasi {_wib(bi.get('t'))})"]
    hs = ar['h1_struct']
    ch1 = 'low' if not short else 'high'
    if hs:
        o += [f"2. Struktur H1 saat ini : P lama {_wib(hs['p_old'][0])} @ {g(hs['p_old'][1])} ditembus P baru {_wib(hs['p_new'][0])} @ {g(hs['p_new'][1])}" + (f" (break close {_wib(hs['brk'])})" if hs['brk'] else '')]
    else:
        o += ["2. Struktur H1 saat ini : belum ada struktur baru sesudah MSS (swing = titik terjauh sejak swing yang di-break)"]
    o += [f"   Swing struktur ({ch1}, ujung FVG dicari dari sini) : {_wib(ar['h1_swing'][0])} @ {g(ar['h1_swing'][1])}",
          f"   Titik {'terendah' if short else 'tertinggi'} (TP) : {_wib(ar['top_ts'])} @ {g(ar['top_raw'])} (saat pencarian MSS M5 dimulai)",
          f"3. FVG H1 candle 1 / 2 / 3 : {_wib(ar['fvg'][0])} / {_wib(ar['fvg'][1])} / {_wib(ar['fvg'][2])}", f"   Gap FVG (sisa yang dipakai) : {g(min(ar['fvg'][3], ar['fvg'][4]))} sampai {g(max(ar['fvg'][3], ar['fvg'][4]))}",
          f"   Gap FVG awal : {g(min(ar['fvg'][3], ar['fvg_x']['top0']))} sampai {g(max(ar['fvg'][3], ar['fvg_x']['top0']))}", f"   Tertutup sebagian : {ar['fvg_x']['fill'] * 100:.0f}%",
          (f"   Volume candle ke-2 FVG : {ar['fvg_x']['c2vol']:.8g} (terbesar dari {ar['fvg_x']['ngrp']} FVG di struktur ini)" if ar['fvg_x'].get('c2vol') is not None and SMC_FVG_VOL else "   Volume candle ke-2 : tidak dipakai"),
          f"   Asal FVG : terbentuk sesudah swing struktur ke-{ar['fvg_x']['nst']} dari {ar['fvg_x']['nall']} struktur bias ini" + (' (struktur sebelumnya)' if ar['fvg_x']['nst'] < ar['fvg_x']['nall'] else ' (struktur saat ini)'),
          f"4. Pemicu tersentuh (M5) : {_wib(ar['touch_ts'])}"]
    o += ([f"   Pemicu = open candle kedua FVG H1 : {g(ar['fvg_x']['trig_lvl'])}"] if SMC_TRIG == 'open2' else [f"   Pemicu = tepi gap FVG : {g(ar['fvg_x']['trig_lvl'])}"])
    if SMC_FVG_ZONE:
        o += [f"   Zona FVG : swing struktur {g(ar['fvg_x']['fib_sw'][1])} ({_wib(ar['fvg_x']['fib_sw'][0])}) sampai P yang di-break {g(ar['fvg_x']['zone_p'][1])} ({_wib(ar['fvg_x']['zone_p'][0])})"]
    if SMC_FIB > 0:
        o += [f"   Fibonacci : 100% = swing {g(ar['fvg_x']['fib_sw'][1])} ({_wib(ar['fvg_x']['fib_sw'][0])}), 0% = tertinggi {g(ar['fvg_x']['fib_top'][1])} ({_wib(ar['fvg_x']['fib_top'][0])})",
              f"   Gap berada di kedalaman : {ar['fvg_x']['d_top'] * 100:.0f}% sampai {ar['fvg_x']['d_bot'] * 100:.0f}%"]
    if ar.get('rev'):
        rv = ar['rev']; nm = lambda x: 'Long' if x == 'L' else 'Short'
        ob_, tp_ = rv['obs'], rv['tp']
        o = o[:n0] + [f"0r. SETUP BALIKAN (melawan bias H1 {nm(rv['parent_dir'])}) : setup {nm(rv['parent_dir'])} terhalang FVG H1 berlawanan, jadi entry {tr['d']} saat gap halangan tersentuh",
                      f"1. Bias H1 : {nm(rv['parent_dir'])}; setup awal {nm(rv['parent_dir'])} mulai dipantau M5 pada {_wib(rv['parent_touch_ts'])} (gap FVG tersentuh)",
                      f"2. FVG halangan H1 (candle 1 / 2 / 3) : {_wib(ob_[0])} / {_wib(ob_[1])} / {_wib(ob_[2])}", f"   Gap FVG halangan : {g(min(ob_[3], ob_[4]))} sampai {g(max(ob_[3], ob_[4]))}",
                      f"3. Pemicu = gap FVG halangan tersentuh (M5) : {_wib(rv['touch_ts'])} @ {g(ob_[5])}",
                      f"4. TP = gap FVG struktur yang lebih bawah (candle 1 / 2 / 3) : {_wib(tp_[0])} / {_wib(tp_[1])} / {_wib(tp_[2])}", f"   Gap FVG TP : {g(min(tp_[3], tp_[4]))} sampai {g(max(tp_[3], tp_[4]))}, level TP {g(tp_[5])}" + (f" (sisa gap FVG yang sudah termakan {tp_[6] * 100:.0f}%, bagian yang masih tersedia)" if len(tp_) > 6 and tp_[6] > 0 else "")]
    if ar.get('same') and not ar.get('rev'):
        o += [f"0s. SETUP SEARAH : FVG baru searah terbentuk sesudah FVG sebelumnya tersentuh ({_wib(ar['same_prev'])}); FVG baru ini disentuh, halangan FVG H1 dicek ulang, TP di tertinggi"]
    if ar.get('retrig') and not ar.get('rev'):
        o += [f"0p. PEMICU ULANG : sisa gap FVG struktur yang sudah termakan {ar['fvg_x']['fill'] * 100:.0f}% disentuh lagi; halangan FVG H1 dicek ulang sebelum entry"]
    if p.get('hedge'):
        o += [f"0. Mode HEDGE : saat entry ini, posisi arah lawan ({'Long' if short else 'Short'}) masih terbuka"]
    if ar.get('legacy'):
        lgd = ar['legacy']
        o += [f"1a. FVG dari bias SEBELUMNYA : MSS H1 {_wib(lgd['t'])} (swing {g(lgd['s'][1])} di-break close {g(lgd['close'])}) mengganti bias ke {'Short' if lgd['new'] == 'S' else 'Long'}, tapi FVG {tr['d']} lama tetap dipakai; TP = titik {'terendah' if short else 'tertinggi'} ujung MSS tersebut"]
    if ar.get('flip'):
        fl = ar['flip']
        o += [f"4x. Bias H1 berganti saat monitoring M5 ({_wib(fl['t'])}): swing {g(fl['s'][1])} ({_wib(fl['s'][0])}) di-break close {g(fl['close'])} -> monitoring TETAP lanjut dengan bias sebelumnya ({tr['d']})"]
    if ar.get('new_fvg'):
        nf = ar['new_fvg']
        o += [f"4a. FVG H1 baru searah terbentuk (candle 1 / 2 / 3) : {_wib(nf[0])} / {_wib(nf[1])} / {_wib(nf[2])}", f"    Gap FVG baru : {g(min(nf[3], nf[4]))} sampai {g(max(nf[3], nf[4]))}",
              f"4b. Pemicu = wick {'bawah' if short else 'atas'} candle pertama FVG baru : {g(nf[3])}", f"    Pemicu tersentuh (M5), mulai cari struktur + MSS : {_wib(ar['touch2_ts'])}"]
    for q, s_ in enumerate(p['m5'], 1):
        o += [f"5.{q} Struktur M5 {q} : P lama {_wib(s_['p_old'][0])} @ {g(s_['p_old'][1])} ditembus P baru {_wib(s_['p_new'][0])} @ {g(s_['p_new'][1])}" + (f" (break close {_wib(s_['brk'])})" if s_['brk'] else ''),
              f"     Swing struktur M5 {q} : {_wib(s_['s'][0])} @ {g(s_['s'][1])}"]
    o += [f"6. MSS M5 (close menembus swing {g(p['m5'][-1]['s'][1])}) : {_wib(p['mss_ts'])}, close {g(p['mss_close'])}",
          f"Entry market (close candle MSS) : {g(tr['entry'])}", f"Entry terisi : {_wib(tr['entry_ts'])}",
          f"SL (ujung MSS) : {g(tr['sl'])} ({_wib(p['sl_ts'])})", f"TP ({'gap FVG struktur lebih bawah' if ar.get('rev') else ({'obstacle': 'gap FVG H1 penghalang', 'prev': 'gap FVG bias/struktur sebelumnya'}.get(p.get('tp_src'), 'terendah' if short else 'tertinggi'))}) : {g(tr['tp'])}" + (f" (DIPANJANGKAN dari {g(p['tp_orig'])} supaya RR 1:{SMC_MIN_RR:g})" if p.get('extended') else ''), f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['sl_pct']:.2f}%", f"Jarak TP : {tr['tp_pct']:.2f}%"]
    ti = p.get('tp_info')
    if ti and p.get('tp_src') == 'obstacle':
        o += [f"TP di FVG penghalang H1 (candle 1 / 2 / 3) : {_wib(ti['c'][0])} / {_wib(ti['c'][1])} / {_wib(ti['c'][2])}", f"   Gap FVG penghalang : {g(min(ti['gap']))} sampai {g(max(ti['gap']))} (TP di tepi terdekat)"]
    elif ti and p.get('tp_src') == 'prev':
        o += [f"TP di FVG bias sebelumnya, struktur ke-{ti['grp']} dari {ti['nprev']} struktur (candle 1 / 2 / 3) : {_wib(ti['c'][0])} / {_wib(ti['c'][1])} / {_wib(ti['c'][2])}", f"   Gap FVG target : {g(min(ti['gap']))} sampai {g(max(ti['gap']))} (TP di tepi terdekat)"]
    dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    o += [f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {g(tr['exit_px'])}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]
    return o


def _smc_struct_txt(only=None):
    if SMC_ENGINE in ('fvg', 'fvg2'):
        return _smcf_struct_txt(only)
    syms = [only] if only else list(_SMC_LOG)
    o = ["STRUKTUR H1 (SMC simple) - struktur, break, MSS, dan pergantian bias. Tanpa trade.",
         f"Waktu = WIB, candle H1 ditulis jam BUKA-nya. Struktur = P lama ditembus {'CLOSE' if SMC_H1_BREAK == 'close' else 'wick'} lalu P baru (fractal 1 kiri-kanan) terkonfirmasi; swing = titik berlawanan di antara kedua P.",
         "Swing di-break close = MSS = bias langsung ganti.", ""]
    for sy in syms:
        d = _SMC_LOG.get(sy)
        if not d:
            continue
        lg = d['log']
        o += ["=" * 60, f"COIN : {sy}", f"Data H1 : {_wib(d['first'])} s/d {_wib(d['last'])} ({d['n']} candle H1)",
              f"Total struktur : {sum(1 for e in lg if e['type'] == 'struktur')}", f"Total MSS (ganti bias) : {sum(1 for e in lg if e['type'] == 'mss')}", ""]
        for q, e in enumerate(lg, 1):
            nm = {'L': 'Long', 'S': 'Short'}
            if e['type'] == 'struktur':
                o += [f"#{q} STRUKTUR {'bullish' if e['bias'] == 'L' else 'bearish'} (bias {nm[e['bias']]})", f"Terkonfirmasi : {_wib(e['t'])}",
                      f"P lama : {_wib(e['p_old'][0])} @ {e['p_old'][1]:.8g}"] + ([f"Break close : {_wib(e['brk'])} @ {e['brk_close']:.8g}"] if e['brk'] else []) + \
                     [f"P baru : {_wib(e['p_new'][0])} @ {e['p_new'][1]:.8g}", f"Swing struktur : {_wib(e['s'][0])} @ {e['s'][1]:.8g}", ""]
            elif e['type'] == 'break':
                o += [f"#{q} BREAK close di {'atas' if e['bias'] == 'L' else 'bawah'} P {_wib(e['p'][0])} @ {e['p'][1]:.8g}", f"Candle : {_wib(e['cts'])}, close {e['close']:.8g}", ""]
            else:
                o += [f"#{q} MSS -> bias {nm[e['old']]} berganti ke {nm[e['new']]}", f"Swing yang di-break : {_wib(e['s'][0])} @ {e['s'][1]:.8g}", f"Candle break : {_wib(e['cts'])}, close {e['close']:.8g}", ""]
    return '\n'.join(o).encode('utf-8')


def _smc_funnel(f):
    if SMC_ENGINE == 'fvg2':
        return _smcg_funnel(f)
    if SMC_ENGINE == 'fvg':
        return _smcf_funnel(f)
    return [f"Candle H1 dibaca : {f.get('h1', 0)}", f"Struktur H1 (P ditembus P baru) : {f.get('smc_struct', 0)}", f"Break close P (tanda struktur) : {f.get('smc_break', 0)}",
            f"MSS H1 (swing di-break, bias ganti) : {f.get('smc_mss', 0)}", f"Bias dimulai / berganti : {f.get('smc_bias', 0)}",
            f"Gap FVG tersentuh -> tunggu FVG H1 baru searah : {f.get('smc_wait', 0)}", f"  FVG H1 baru terbentuk (pemicu dipasang) : {f.get('smc_wait_new', 0)}", f"  gugur: bias H1 berganti (MSS) saat menunggu : {f.get('smc_wait_cancel', 0)}",
            f"Pemicu tersentuh -> cari struktur+MSS M5 : {f.get('smc_fvg_arm', 0)}", f"  di antaranya FVG tertutup sebagian : {f.get('smc_fvg_partial', 0)}", f"  di antaranya FVG dari struktur sebelumnya : {f.get('smc_fvg_old', 0)}", f"  gugur: harga kembali ke titik tertinggi/terendah sebelum MSS : {f.get('smc_cancel_top', 0)}",
            f"  entry saat posisi arah lawan masih terbuka (hedge) : {f.get('smc_hedge_entry', 0)}", f"  di antaranya FVG dari bias sebelumnya (MSS H1) : {f.get('smc_legacy_arm', 0)}", f"  entry dari FVG bias sebelumnya : {f.get('smc_legacy_entry', 0)}", f"  gugur: bias H1 berganti saat mencari : {f.get('smc_cancel_bias', 0)}", f"  MSS H1 terjadi saat monitoring, monitoring dilanjutkan : {f.get('smc_keep_flip', 0)}", f"  entry yang terjadi sesudah MSS H1 (bias sebelumnya) : {f.get('smc_flip_entry', 0)}", f"  masih mencari di akhir data : {f.get('smc_pending', 0)}",
            f"Struktur M5 terbentuk : {f.get('smc_m5_struct', 0)}", f"MSS M5 terbentuk : {f.get('smc_m5_mss', 0)}", f"TP di titik tertinggi/terendah : {f.get('smc_tp_top', 0)}", f"TP di gap FVG halangan H1 : {f.get('smc_tp_obstacle', 0)}", f"TP di gap FVG bias/struktur sebelumnya : {f.get('smc_tp_prev', 0)}",
            f"Setup searah tanpa halangan (tidak entry, mode hanya-balikan) : {f.get('smc_norev_skip', 0)}", f"Fase MSS tanpa FVG target -> tidak entry : {f.get('smc_tp_none', 0)}", f"  tidak entry karena ada halangan FVG H1 berlawanan (mode skip/reverse) : {f.get('smc_blocked', 0)}", f"    setup balikan dipasang (tunggu gap halangan tersentuh) : {f.get('smc_rev_pending', 0)}", f"    tidak ada setup balikan (tak ada halangan di depan harga / tak ada FVG struktur lebih bawah) : {f.get('smc_rev_none', 0)}",
            f"    balikan gugur (harga mencapai TP lebih dulu) : {f.get('smc_rev_cancel', 0)}", f"    balikan: halangan tersentuh -> cari struktur+MSS M5 : {f.get('smc_rev_arm', 0)}", f"    balikan: entry : {f.get('smc_rev_entry', 0)}", f"    balikan: TP memakai sisa gap FVG yang sudah termakan : {f.get('smc_rev_tp_rem', 0)}",
            f"Setup searah (FVG baru sesudah FVG sebelumnya tersentuh): pemicu {f.get('smc_same_arm', 0)}, entry {f.get('smc_same_entry', 0)}", f"Sisa gap FVG tersimpan (FVG tersentuh tapi belum 100%) : {f.get('smc_rem_new', 0)}", f"  sisa gap disentuh lagi -> pemicu ulang M5 searah : {f.get('smc_rem_retrig', 0)}", f"  dilewati (SL/TP tidak valid atau RR kurang) : {f.get('smc_invalid', 0)}", f"  TP dipanjangkan karena RR di bawah minimal : {f.get('smc_extended', 0)}",
            f"Entry market : {f.get('signal', 0)}", f"Posisi terbuka di akhir data : {f.get('smc_open', 0)}"]


def _smc_note():
    if SMC_ENGINE == 'fvg2':
        return ("<div class='note'>Mode <b>smc_simple / FVG to FVG</b>: entry di setiap FVG H1 (setelah <b>struktur + MSS M5</b>), TP di gap FVG arah lawan; posisi ditutup kalau FVG arah lawan terbentuk.</div>")
    if SMC_ENGINE == 'fvg':
        return ("<div class='note'>Mode <b>smc_simple / engine FVG saja</b>: tanpa struktur, MSS, atau bias H1. Semua FVG H1 (dua arah) disimpan sampai gap habis → gap tersentuh → <b>struktur + MSS M5</b>; "
                "setup biasa terhalang FVG lawan → halangan jadi pemicu <b>balikan</b>, TP di sisa gap FVG setup awal.</div>")
    return (f"<div class='note'>Mode <b>smc_simple</b>: H1 struktur (P ditembus P baru lewat {'close' if SMC_H1_BREAK == 'close' else 'wick'}) → swing di-break = <b>MSS</b> → bias ganti → "
            f"FVG (boleh sebagian, boleh struktur sebelumnya) → gap tersentuh → <b>struktur + MSS M5</b> → entry market di close MSS, SL ujung MSS, TP titik tertinggi.</div>")


# ============================================================
# ENGINE "FVG SAJA" (SMC_ENGINE=fvg): tanpa struktur / MSS / bias H1.
# - Semua FVG H1 (bullish dan bearish) yang gap-nya masih ada disimpan terus (sisa gap = bagian yang belum termakan), dipakai untuk pemicu dan TP.
# - Gap FVG tersentuh (harga menyentuh sisa gap, setelah sebelumnya menjauh) -> monitoring M5 searah FVG (struktur + MSS M5 -> entry market, SL ujung MSS).
# - Setup BIASA: TP = titik tertinggi (Short: terendah) sejak FVG terbentuk. Kalau ada FVG lawan (masih ada gap) di depan harga sebelum TP -> TIDAK entry;
#   FVG lawan terdekat ditandai sebagai pemicu BALIKAN. Saat FVG lawan itu tersentuh -> monitoring M5 searah FVG lawan itu (balikan), TP di sisa gap FVG setup awal
#   (atau FVG searah setup awal yang lebih jauh kalau gap-nya sudah habis). FVG yang ditandai tetap FVG biasa (disimpan, bisa jadi pemicu/TP).
# - Default hanya setup BALIKAN yang entry (SMC_FVGE_NORMAL=1 = setup biasa tanpa halangan juga entry).
# ============================================================
SMC_ENGINE = os.environ.get('SMC_ENGINE', 'struct').strip().lower()            # struct (default) = engine struktur/MSS/bias H1 | fvg = FVG saja (balikan) | fvg2 = FVG to FVG
SMCF_NORMAL = os.environ.get('SMC_FVGE_NORMAL', '0').strip() == '1'            # 0 (default) = hanya setup balikan yang entry | 1 = setup biasa tanpa halangan juga entry
SMCF_MAXAGE_D = float(os.environ.get('SMC_FVGE_MAXAGE_DAYS', '0'))             # 0 = FVG disimpan terus sampai gap-nya habis | >0 = buang FVG yang lebih tua dari N hari


class _FvgPool:
    """Kumpulan FVG satu arah di 'ruang arahnya' (Short dicerminkan): gap = [bot, top], top = sisa gap paling dekat harga datang."""
    def __init__(self, cap):
        self.top = np.zeros(cap); self.bot = np.zeros(cap); self.away = np.zeros(cap, dtype=bool); self.alive = np.zeros(cap, dtype=bool)
        self.avail = np.zeros(cap, dtype=np.int64); self.meta = []; self.m = 0

    def add(self, top, bot, avail, meta):
        k = self.m
        self.top[k] = top; self.bot[k] = bot; self.away[k] = True; self.alive[k] = True; self.avail[k] = avail
        self.meta.append(meta); self.m += 1
        return k


def smcf_process(symbol, m5df):
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    O5 = m5df['open'].values.astype(float); H5 = m5df['high'].values.astype(float)
    L5 = m5df['low'].values.astype(float); C5 = m5df['close'].values.astype(float)
    n5 = len(TS5)
    h1 = build_h1(m5df)
    n = len(h1)
    st = dict(h1=n, signal=0, smc_struct=0, smc_mss=0, smc_bias=0, smc_fvg_arm=0, smc_cancel_top=0, smc_cancel_bias=0, smc_m5_struct=0, smc_m5_mss=0, smc_invalid=0, smc_pending=0, smc_open=0,
              fe_fvg=0, fe_fvg_bull=0, fe_fvg_bear=0, fe_trig=0, fe_trig_norm=0, fe_trig_rev=0, fe_filled=0, fe_block=0, fe_rev_notp=0, fe_cancel=0, fe_norev_skip=0, fe_rev_entry=0, fe_norm_entry=0, fe_hedge=0)
    log = []
    _SMC_LOG[symbol] = dict(log=log, first=None, last=None, n=n)
    cands = []
    if n < 10:
        return cands, st
    T = h1['ts'].values.astype(np.int64)
    O, H, L, C = (h1[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    _SMC_LOG[symbol].update(first=int(T[0]), last=int(T[-1]))
    A1 = {'L': (H, L, C, O), 'S': (-L, -H, -C, -O)}
    A5 = {'L': (H5, L5, C5, O5), 'S': (-L5, -H5, -C5, -O5)}
    OPP = {'L': 'S', 'S': 'L'}
    need5 = SMC_M5_BREAK == 'close'
    pool = {'L': _FvgPool(n + 5), 'S': _FvgPool(n + 5)}
    ARM = {'L': None, 'S': None}; POS = {'L': None, 'S': None}; finished = []
    sgn = lambda b: 1.0 if b == 'L' else -1.0
    age_ms = SMCF_MAXAGE_D * 86400000.0

    def busy(d):
        if SMC_HEDGE:
            return POS[d] is not None or ARM[d] is not None
        return any(POS[x] is not None or ARM[x] is not None for x in 'LS')

    def make_arm(d, k, t, ts_t, top_at):
        Pd = pool[d]; f = Pd.meta[k]; sg = sgn(d)
        Hb5 = A5[d][0]; ctx = f['ctx']
        fill = (f['top0'] - top_at) / (f['top0'] - f['bot']) if f['top0'] > f['bot'] else 0.0
        base = dict(bias=d, f=f, t0=t, touch_ts=ts_t, fill=fill, rem_raw=(sg * f['bot'], sg * top_at), orig_raw=(sg * f['bot'], sg * f['top0']))
        if ctx is None:                                                  # setup biasa: TP = titik tertinggi sejak FVG terbentuk
            a_s = int(np.searchsorted(TS5, f['avail']))
            seg = Hb5[a_s:t + 1]; top_b = float(seg.max()); top_k = a_s + int(np.argmax(seg))
            base.update(kind='normal', top_b=top_b, top_raw=sg * top_b, top_ts=int(TS5[top_k]))
        else:                                                            # setup balikan: TP = sisa gap FVG searah setup awal terdekat di depan harga
            par = ctx['parent']; PD = pool[par]; mp = PD.m
            if mp == 0:
                st['fe_rev_notp'] += 1; return None
            okp = PD.alive[:mp] & (PD.avail[:mp] <= ts_t)
            tp_raw_all = sgn(par) * PD.top[:mp]
            tp_e_all = sg * tp_raw_all
            cand = okp & (tp_e_all > sg * float(C5[t]))
            if not cand.any():
                st['fe_rev_notp'] += 1; return None
            idxs = np.nonzero(cand)[0]; kk = int(idxs[np.argmin(tp_e_all[idxs])])
            pf = PD.meta[kk]; fill2 = (pf['top0'] - float(PD.top[kk])) / (pf['top0'] - pf['bot']) if pf['top0'] > pf['bot'] else 0.0
            base.update(kind='reversal', top_b=float(tp_e_all[kk]), top_raw=float(tp_raw_all[kk]), top_ts=pf['c3'], ctx=dict(ctx),
                        tp_f=dict(c=(pf['c1'], pf['c2'], pf['c3']), dir=par, gap=(sgn(par) * pf['bot'], sgn(par) * float(PD.top[kk])), orig=(sgn(par) * pf['bot'], sgn(par) * pf['top0']), fill=fill2))
        ob = OPP[d]
        base['ch'] = _SmcChain(A5[ob][0], A5[ob][1], A5[ob][2], start=t, need_close=need5)
        return base

    for i in range(n):
        # ---------------- FVG baru saat candle H1 i close ----------------
        if i >= 2:
            for d in 'LS':
                Hd, Ld = A1[d][0], A1[d][1]
                if Ld[i] > Hd[i - 2]:
                    sg = sgn(d); top0 = float(Ld[i]); bot = float(Hd[i - 2])
                    meta = dict(dir=d, c1=int(T[i - 2]), c2=int(T[i - 1]), c3=int(T[i]), top0=top0, bot=bot, avail=int(T[i]) + H1_MS, ctx=None, key=(int(T[i - 2]), d))
                    pool[d].add(top0, bot, meta['avail'], meta)
                    st['fe_fvg'] += 1; st['fe_fvg_bull' if d == 'L' else 'fe_fvg_bear'] += 1
                    log.append(dict(type='fvg', t=meta['avail'], dir=d, gap=(sg * bot, sg * top0), c=(meta['c1'], meta['c2'], meta['c3'])))
        a = int(np.searchsorted(TS5, T[i] + H1_MS))
        b = int(np.searchsorted(TS5, T[i + 1] + H1_MS)) if i + 1 < n else n5
        for t in range(a, b):
            ts_t = int(TS5[t])
            just = {'L': False, 'S': False}
            for d in 'LS':                                                # 1) posisi terbuka: SL dulu, lalu TP
                pos = POS[d]
                if pos is not None:
                    sh = pos['short']
                    hit_sl = (H5[t] >= pos['sl']) if sh else (L5[t] <= pos['sl'])
                    hit_tp = (L5[t] <= pos['tp']) if sh else (H5[t] >= pos['tp'])
                    if hit_sl or hit_tp:
                        pos.update(why=('SL' if hit_sl else 'TP'), exit_px=(pos['sl'] if hit_sl else pos['tp']), exit_ts=ts_t + M5_MS)
                        finished.append(pos); POS[d] = None
            for d in 'LS':                                                # 2) perbarui sisa gap semua FVG; gap tersentuh (setelah menjauh) -> pemicu monitoring M5
                Pd = pool[d]; m = Pd.m
                if m == 0:
                    continue
                Hb5, Lb5, Cb5, Ob5 = A5[d]
                lowref = Lb5[t] if SMC_TOUCH == 'wick' else min(Ob5[t], Cb5[t])
                al = Pd.alive[:m] & (Pd.avail[:m] <= ts_t)
                if age_ms > 0:
                    al = al & ((ts_t - Pd.avail[:m]) <= age_ms)
                if not al.any():
                    continue
                top = Pd.top[:m]; bot = Pd.bot[:m]; away = Pd.away[:m]
                touch = al & away & (lowref <= top)
                if touch.any() and not busy(d):
                    idxs = np.nonzero(touch)[0]; k = int(idxs[np.argmax(top[idxs])])
                    ar = make_arm(d, k, t, ts_t, float(top[k]))
                    if ar is not None:
                        ARM[d] = ar; just[d] = True; st['smc_fvg_arm'] += 1; st['fe_trig'] += 1; st['fe_trig_rev' if ar['kind'] == 'reversal' else 'fe_trig_norm'] += 1
                        log.append(dict(type='trig', t=ts_t, dir=d, kind=ar['kind'], gap=ar['rem_raw'], fill=ar['fill']))
                away[touch] = False
                ins = al & ~away
                deep = ins & (lowref < top)
                if deep.any():
                    top[deep] = lowref
                filled = al & (lowref <= bot)
                if filled.any():
                    st['fe_filled'] += int(filled.sum()); Pd.alive[:m][filled] = False
                left = ins & ~filled & (lowref > top)
                if left.any():
                    away[left] = True
            for d in 'LS':                                                # 3) cari struktur + MSS di M5 (per arah)
                ar = ARM[d]
                if ar is None:
                    continue
                Hb5 = A5[d][0]
                if not just[d] and Hb5[t] >= ar['top_b']:
                    st['fe_cancel'] += 1; st['smc_cancel_top'] += 1; ARM[d] = None; continue    # harga mencapai TP/tertinggi sebelum MSS -> gugur
                for e in ar['ch'].step(t):
                    if e[0] == 'struct':
                        st['smc_m5_struct'] += 1
                    elif e[0] == 'mss':
                        st['smc_m5_mss'] += 1
                        short = d == 'S'; ch_ = ar['ch']; last = ch_.structs[-1]; new_idx = last['p_new'][0]
                        sl = float(H5[new_idx:t + 1].max()) * (1 + SMC_SL_BUF) if short else float(L5[new_idx:t + 1].min()) * (1 - SMC_SL_BUF)
                        entry = float(C5[t]); sgp = sgn(d); eb = sgp * entry
                        if ar['kind'] == 'normal':                       # halangan: FVG lawan (masih ada gap) di depan harga sebelum TP -> tidak entry, tandai sebagai pemicu balikan
                            PO = pool[OPP[d]]; mo = PO.m; blk = None
                            if mo:
                                alo = PO.alive[:mo] & (PO.avail[:mo] <= ts_t + M5_MS)
                                near_e = -PO.top[:mo]
                                cnd = alo & (near_e > eb) & (near_e < ar['top_b'])
                                if cnd.any():
                                    idxs = np.nonzero(cnd)[0]; blk = int(idxs[np.argmin(near_e[idxs])])
                            if blk is not None:
                                f2 = PO.meta[blk]
                                f2['ctx'] = dict(parent=d, parent_f=ar['f'], parent_touch_ts=ar['touch_ts'], block_ts=ts_t)
                                st['fe_block'] += 1
                                log.append(dict(type='block', t=ts_t, dir=d, obs=(f2['c1'], f2['c2'], f2['c3']), obs_dir=OPP[d]))
                                ARM[d] = None; break
                            if not SMCF_NORMAL:
                                st['fe_norev_skip'] += 1; ARM[d] = None; break
                        tp = ar['top_raw']
                        ok = (tp < entry < sl) if short else (sl < entry < tp)
                        rr = abs(tp - entry) / abs(entry - sl) if ok else 0.0
                        tp_orig = tp; extended = False
                        if ok and rr < SMC_MIN_RR and SMC_RR_MODE == 'extend' and ar['kind'] == 'normal':
                            tp = entry - SMC_MIN_RR * abs(entry - sl) if short else entry + SMC_MIN_RR * abs(entry - sl)
                            rr = SMC_MIN_RR; extended = True
                        if not ok or rr < SMC_MIN_RR:
                            st['smc_invalid'] += 1; ARM[d] = None; break
                        sg5 = 1.0 if short else -1.0
                        m5s = [dict(p_old=(int(TS5[s_['p_old'][0]]), sg5 * s_['p_old'][1]), p_new=(int(TS5[s_['p_new'][0]]), sg5 * s_['p_new'][1]),
                                    s=(int(TS5[s_['s'][0]]), sg5 * s_['s'][1]), brk=(int(TS5[s_['brk']]) if s_['brk'] is not None else None)) for s_ in ch_.structs]
                        k_sl = new_idx + int(np.argmax(H5[new_idx:t + 1]) if short else np.argmin(L5[new_idx:t + 1]))
                        other = 'S' if d == 'L' else 'L'
                        newpos = dict(short=short, entry=entry, sl=sl, tp=tp, tp_orig=tp_orig, extended=extended, rr=rr, fill_ts=ts_t + M5_MS, mss_ts=ts_t, mss_close=entry,
                                      sl_ts=int(TS5[k_sl]), ar=ar, m5=m5s, new_idx_ts=int(TS5[new_idx]), hedge=bool(SMC_HEDGE and POS[other] is not None))
                        st['fe_hedge'] += 1 if newpos['hedge'] else 0
                        st['fe_rev_entry' if ar['kind'] == 'reversal' else 'fe_norm_entry'] += 1
                        POS[d] = newpos; ARM[d] = None; break
    for d in 'LS':
        if ARM[d] is not None:
            st['smc_pending'] += 1
        if POS[d] is not None:
            POS[d].update(why=None, exit_px=None, exit_ts=None); finished.append(POS[d]); st['smc_open'] += 1
    for p_ in finished:
        dist = abs(p_['entry'] - p_['sl']); short = p_['short']; why = p_['why']; xp = p_.get('exit_px')
        gross = None if why is None else (((p_['entry'] - xp) if short else (xp - p_['entry'])) / dist)
        st['signal'] += 1
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='smcf', entry=p_['entry'], sl=p_['sl'], tp=p_['tp'], rr=p_['rr'], dist=dist,
                          entry_ts=p_['fill_ts'], exit_ts=p_.get('exit_ts'), exit_px=xp, why=why, gross_r=gross, place_ts=p_['fill_ts'],
                          sl_pct=dist / p_['entry'] * 100, tp_pct=abs(p_['tp'] - p_['entry']) / p_['entry'] * 100, smcf=p_))
    cands.sort(key=lambda x: x['entry_ts'])
    return cands, st


def _smcf_block(k, tr):
    g = lambda v: f"{v:.8g}"
    p = tr['smcf']; ar = p['ar']; short = tr['d'] == 'Short'; f = ar['f']; sg = 1.0 if ar['bias'] == 'L' else -1.0
    nm = lambda x: 'Long' if x == 'L' else 'Short'
    gross = tr['r'] + tr['fee_r']
    rev = ar['kind'] == 'reversal'
    o = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {gross:+.2f}R", f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena",
         f"Mode : FVG saja (tanpa struktur / MSS / bias H1)", f"Jenis setup : {'BALIKAN (entry di FVG halangan, melawan setup awal yang terhalang)' if rev else 'BIASA'}"]
    if p.get('hedge'):
        o += [f"0. Mode HEDGE : saat entry ini, posisi arah lawan ({'Long' if short else 'Short'}) masih terbuka"]
    o += [f"1. FVG pemicu H1 ({'bullish' if ar['bias'] == 'L' else 'bearish'}) candle 1 / 2 / 3 : {_wib(f['c1'])} / {_wib(f['c2'])} / {_wib(f['c3'])}",
          f"   Gap FVG awal : {g(min(ar['orig_raw']))} sampai {g(max(ar['orig_raw']))}", f"   Sisa gap saat disentuh : {g(min(ar['rem_raw']))} sampai {g(max(ar['rem_raw']))} (sudah termakan {ar['fill'] * 100:.0f}%)",
          f"2. Gap FVG tersentuh (M5) : {_wib(ar['touch_ts'])}"]
    if rev:
        cx = ar['ctx']; pf = cx['parent_f']; tf = ar['tp_f']
        o += [f"3. Asal balikan : setup {nm(cx['parent'])} dari FVG {nm(cx['parent'])} (candle 1 / 2 / 3 : {_wib(pf['c1'])} / {_wib(pf['c2'])} / {_wib(pf['c3'])}) mulai dipantau M5 {_wib(cx['parent_touch_ts'])}",
              f"   Saat MSS M5 {_wib(cx['block_ts'])} mau entry {nm(cx['parent'])}, ternyata ada FVG halangan (= FVG pemicu di atas), jadi entry ditunda sampai halangan tersentuh",
              f"4. TP = sisa gap FVG {nm(tf['dir'])} (candle 1 / 2 / 3 : {_wib(tf['c'][0])} / {_wib(tf['c'][1])} / {_wib(tf['c'][2])})",
              f"   Gap FVG TP awal : {g(min(tf['orig']))} sampai {g(max(tf['orig']))}", f"   Sisa gap sekarang : {g(min(tf['gap']))} sampai {g(max(tf['gap']))} (sudah termakan {tf['fill'] * 100:.0f}%), level TP {g(ar['top_raw'])}"]
    else:
        o += [f"3. Titik {'terendah' if short else 'tertinggi'} sejak FVG terbentuk (TP) : {_wib(ar['top_ts'])} @ {g(ar['top_raw'])}"]
    for q, s_ in enumerate(p['m5'], 1):
        o += [f"5.{q} Struktur M5 {q} : P lama {_wib(s_['p_old'][0])} @ {g(s_['p_old'][1])} ditembus P baru {_wib(s_['p_new'][0])} @ {g(s_['p_new'][1])}" + (f" (break close {_wib(s_['brk'])})" if s_['brk'] else ''),
              f"     Swing struktur M5 {q} : {_wib(s_['s'][0])} @ {g(s_['s'][1])}"]
    o += [f"6. MSS M5 (close menembus swing {g(p['m5'][-1]['s'][1])}) : {_wib(p['mss_ts'])}, close {g(p['mss_close'])}",
          f"Entry market (close candle MSS) : {g(tr['entry'])}", f"Entry terisi : {_wib(tr['entry_ts'])}",
          f"SL (ujung MSS) : {g(tr['sl'])} ({_wib(p['sl_ts'])})", f"TP ({'sisa gap FVG' if rev else ('terendah' if short else 'tertinggi')}) : {g(tr['tp'])}" + (f" (DIPANJANGKAN dari {g(p['tp_orig'])})" if p.get('extended') else ''),
          f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['sl_pct']:.2f}%", f"Jarak TP : {tr['tp_pct']:.2f}%"]
    dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    o += [f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {g(tr['exit_px'])}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]
    return o


def _smcf_funnel(f):
    return [f"Candle H1 dibaca : {f.get('h1', 0)}", f"FVG H1 terbentuk (disimpan sampai gap habis) : {f.get('fe_fvg', 0)} (bullish {f.get('fe_fvg_bull', 0)}, bearish {f.get('fe_fvg_bear', 0)})",
            f"FVG gap habis (tertutup 100%) : {f.get('fe_filled', 0)}", f"Gap FVG tersentuh -> monitoring M5 : {f.get('fe_trig', 0)} (biasa {f.get('fe_trig_norm', 0)}, balikan {f.get('fe_trig_rev', 0)})",
            f"  gugur: harga mencapai TP/tertinggi sebelum MSS : {f.get('fe_cancel', 0)}", f"  balikan tanpa FVG TP di depan harga (tidak dipasang) : {f.get('fe_rev_notp', 0)}",
            f"Struktur M5 terbentuk : {f.get('smc_m5_struct', 0)}", f"MSS M5 terbentuk : {f.get('smc_m5_mss', 0)}",
            f"  setup biasa terhalang FVG lawan -> FVG halangan ditandai pemicu balikan : {f.get('fe_block', 0)}", f"  setup biasa tanpa halangan, tidak entry (mode hanya-balikan) : {f.get('fe_norev_skip', 0)}",
            f"  dilewati (SL/TP tidak valid atau RR kurang) : {f.get('smc_invalid', 0)}", f"Entry market : {f.get('signal', 0)} (balikan {f.get('fe_rev_entry', 0)}, biasa {f.get('fe_norm_entry', 0)})",
            f"  entry saat posisi arah lawan masih terbuka (hedge) : {f.get('fe_hedge', 0)}", f"Posisi terbuka di akhir data : {f.get('smc_open', 0)}"]


def _smcf_struct_txt(only=None):
    syms = [only] if only else list(_SMC_LOG)
    o = ["LOG FVG (engine FVG saja) - FVG baru, pemicu, dan halangan. Waktu = WIB.", ""]
    for sy in syms:
        d = _SMC_LOG.get(sy)
        if not d:
            continue
        lg = d['log']
        o += ["=" * 60, f"COIN : {sy}", f"Data H1 : {_wib(d['first'])} s/d {_wib(d['last'])} ({d['n']} candle H1)",
              f"FVG baru : {sum(1 for e in lg if e['type'] == 'fvg')}", f"Pemicu monitoring M5 : {sum(1 for e in lg if e['type'] == 'trig')}", f"Halangan ditandai : {sum(1 for e in lg if e['type'] == 'block')}", ""]
        nm = {'L': 'bullish', 'S': 'bearish'}
        for q, e in enumerate(lg, 1):
            if e['type'] == 'fvg':
                o += [f"#{q} FVG {nm[e['dir']]} terbentuk : {_wib(e['t'])}", f"Candle 1 / 2 / 3 : {_wib(e['c'][0])} / {_wib(e['c'][1])} / {_wib(e['c'][2])}", f"Gap : {min(e['gap']):.8g} sampai {max(e['gap']):.8g}", ""]
            elif e['type'] == 'trig':
                o += [f"#{q} PEMICU {'balikan' if e['kind'] == 'reversal' else 'biasa'} ({'Long' if e['dir'] == 'L' else 'Short'}) : {_wib(e['t'])}", f"Sisa gap : {min(e['gap']):.8g} sampai {max(e['gap']):.8g} (termakan {e['fill'] * 100:.0f}%)", ""]
            else:
                o += [f"#{q} HALANGAN ditandai : {_wib(e['t'])}", f"Setup {'Long' if e['dir'] == 'L' else 'Short'} terhalang FVG {nm[e['obs_dir']]} (candle 1 / 2 / 3 : {_wib(e['obs'][0])} / {_wib(e['obs'][1])} / {_wib(e['obs'][2])})", ""]
    return '\n'.join(o).encode('utf-8')


# ============================================================
# ENGINE "FVG to FVG" (SMC_ENGINE=fvg2): entry di SETIAP FVG (setelah monitoring M5), TP di gap FVG ARAH LAIN.
# - Semua FVG H1 (bullish dan bearish) disimpan sampai gap-nya habis (sisa gap = bagian yang belum termakan).
# - Gap FVG tersentuh -> monitoring M5 searah FVG (struktur + MSS M5 -> entry market, SL ujung MSS).
# - TP = tepi terdekat sisa gap FVG arah lawan yang ada di depan harga (FVG bullish -> TP di gap FVG bearish di atas). Tidak ada FVG lawan -> tidak entry.
# - Posisi terbuka ditutup (market, di close candle H1) kalau terbentuk FVG baru arah lawan.
# ============================================================
def smcg_process(symbol, m5df):
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    O5 = m5df['open'].values.astype(float); H5 = m5df['high'].values.astype(float)
    L5 = m5df['low'].values.astype(float); C5 = m5df['close'].values.astype(float)
    n5 = len(TS5)
    h1 = build_h1(m5df)
    n = len(h1)
    st = dict(h1=n, signal=0, smc_struct=0, smc_mss=0, smc_bias=0, smc_fvg_arm=0, smc_cancel_top=0, smc_cancel_bias=0, smc_m5_struct=0, smc_m5_mss=0, smc_invalid=0, smc_pending=0, smc_open=0,
              fe_fvg=0, fe_fvg_bull=0, fe_fvg_bear=0, fe_trig=0, fe_trig_rev=0, fe_block=0, fe_filled=0, fg_notp_arm=0, fg_notp_entry=0, fg_cancel=0, fg_close_fvg=0, fg_hedge=0)
    log = []
    _SMC_LOG[symbol] = dict(log=log, first=None, last=None, n=n)
    cands = []
    if n < 10:
        return cands, st
    T = h1['ts'].values.astype(np.int64)
    O, H, L, C = (h1[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    _SMC_LOG[symbol].update(first=int(T[0]), last=int(T[-1]))
    A1 = {'L': (H, L, C, O), 'S': (-L, -H, -C, -O)}
    A5 = {'L': (H5, L5, C5, O5), 'S': (-L5, -H5, -C5, -O5)}
    OPP = {'L': 'S', 'S': 'L'}
    need5 = SMC_M5_BREAK == 'close'
    pool = {'L': _FvgPool(n + 5), 'S': _FvgPool(n + 5)}
    ARM = {'L': None, 'S': None}; POS = {'L': None, 'S': None}; finished = []
    sgn = lambda b: 1.0 if b == 'L' else -1.0
    age_ms = SMCF_MAXAGE_D * 86400000.0

    def busy(d):
        if SMC_HEDGE:
            return POS[d] is not None or ARM[d] is not None
        return any(POS[x] is not None or ARM[x] is not None for x in 'LS')

    def nearest_opp(d, ts_now, eb):
        """Tepi terdekat sisa gap FVG lawan yang ada di depan harga (ruang arah entry d). Return (edge_e, k) atau None."""
        PO = pool[OPP[d]]; mo = PO.m
        if mo == 0:
            return None
        alo = PO.alive[:mo] & (PO.avail[:mo] <= ts_now)
        if age_ms > 0:
            alo = alo & ((ts_now - PO.avail[:mo]) <= age_ms)
        near_e = -PO.top[:mo]
        cnd = alo & (near_e > eb)
        if not cnd.any():
            return None
        idxs = np.nonzero(cnd)[0]; kk = int(idxs[np.argmin(near_e[idxs])])
        return float(near_e[kk]), kk

    def tp_info(d, kk):
        PO = pool[OPP[d]]; pf = PO.meta[kk]; so = sgn(OPP[d])
        fill2 = (pf['top0'] - float(PO.top[kk])) / (pf['top0'] - pf['bot']) if pf['top0'] > pf['bot'] else 0.0
        return dict(c=(pf['c1'], pf['c2'], pf['c3']), dir=OPP[d], gap=(so * pf['bot'], so * float(PO.top[kk])), orig=(so * pf['bot'], so * pf['top0']), fill=fill2)

    def make_arm(d, k, t, ts_t, top_at):
        Pd = pool[d]; f = Pd.meta[k]; sg = sgn(d)
        res = nearest_opp(d, ts_t, sg * float(C5[t]))
        if res is None:
            st['fg_notp_arm'] += 1; return None                          # tidak ada FVG lawan di depan harga = tidak ada target TP
        fill = (f['top0'] - top_at) / (f['top0'] - f['bot']) if f['top0'] > f['bot'] else 0.0
        ob = OPP[d]
        return dict(bias=d, f=f, kind='fvg', t0=t, touch_ts=ts_t, fill=fill, rem_raw=(sg * f['bot'], sg * top_at), orig_raw=(sg * f['bot'], sg * f['top0']),
                    top_b=res[0], top_raw=sg * res[0], ch=_SmcChain(A5[ob][0], A5[ob][1], A5[ob][2], start=t, need_close=need5))

    for i in range(n):
        # ---------------- FVG baru saat candle H1 i close ----------------
        if i >= 2:
            for d in 'LS':
                Hd, Ld = A1[d][0], A1[d][1]
                if Ld[i] > Hd[i - 2]:
                    sg = sgn(d); top0 = float(Ld[i]); bot = float(Hd[i - 2])
                    meta = dict(dir=d, c1=int(T[i - 2]), c2=int(T[i - 1]), c3=int(T[i]), top0=top0, bot=bot, avail=int(T[i]) + H1_MS, ctx=None, key=(int(T[i - 2]), d))
                    pool[d].add(top0, bot, meta['avail'], meta)
                    st['fe_fvg'] += 1; st['fe_fvg_bull' if d == 'L' else 'fe_fvg_bear'] += 1
                    log.append(dict(type='fvg', t=meta['avail'], dir=d, gap=(sg * bot, sg * top0), c=(meta['c1'], meta['c2'], meta['c3'])))
                    q = OPP[d]; pos = POS[q]                              # FVG arah lawan terbentuk -> posisi ditutup di close candle H1 ini
                    if pos is not None:
                        pos.update(why='FVG', exit_px=float(C[i]), exit_ts=int(T[i]) + H1_MS)
                        finished.append(pos); POS[q] = None; st['fg_close_fvg'] += 1
        a = int(np.searchsorted(TS5, T[i] + H1_MS))
        b = int(np.searchsorted(TS5, T[i + 1] + H1_MS)) if i + 1 < n else n5
        for t in range(a, b):
            ts_t = int(TS5[t])
            just = {'L': False, 'S': False}
            for d in 'LS':                                                # 1) posisi terbuka: SL dulu, lalu TP (sentuh gap FVG lawan)
                pos = POS[d]
                if pos is not None:
                    sh = pos['short']
                    hit_sl = (H5[t] >= pos['sl']) if sh else (L5[t] <= pos['sl'])
                    hit_tp = (L5[t] <= pos['tp']) if sh else (H5[t] >= pos['tp'])
                    if hit_sl or hit_tp:
                        pos.update(why=('SL' if hit_sl else 'TP'), exit_px=(pos['sl'] if hit_sl else pos['tp']), exit_ts=ts_t + M5_MS)
                        finished.append(pos); POS[d] = None
            for d in 'LS':                                                # 2) perbarui sisa gap semua FVG; gap tersentuh (setelah menjauh) -> pemicu monitoring M5
                Pd = pool[d]; m = Pd.m
                if m == 0:
                    continue
                Hb5, Lb5, Cb5, Ob5 = A5[d]
                lowref = Lb5[t] if SMC_TOUCH == 'wick' else min(Ob5[t], Cb5[t])
                al = Pd.alive[:m] & (Pd.avail[:m] <= ts_t)
                if age_ms > 0:
                    al = al & ((ts_t - Pd.avail[:m]) <= age_ms)
                if not al.any():
                    continue
                top = Pd.top[:m]; bot = Pd.bot[:m]; away = Pd.away[:m]
                touch = al & away & (lowref <= top)
                if touch.any() and not busy(d):
                    idxs = np.nonzero(touch)[0]; k = int(idxs[np.argmax(top[idxs])])
                    ar = make_arm(d, k, t, ts_t, float(top[k]))
                    if ar is not None:
                        ARM[d] = ar; just[d] = True; st['smc_fvg_arm'] += 1; st['fe_trig'] += 1
                        log.append(dict(type='trig', t=ts_t, dir=d, kind='normal', gap=ar['rem_raw'], fill=ar['fill']))
                away[touch] = False
                ins = al & ~away
                deep = ins & (lowref < top)
                if deep.any():
                    top[deep] = lowref
                filled = al & (lowref <= bot)
                if filled.any():
                    st['fe_filled'] += int(filled.sum()); Pd.alive[:m][filled] = False
                left = ins & ~filled & (lowref > top)
                if left.any():
                    away[left] = True
            for d in 'LS':                                                # 3) cari struktur + MSS di M5 (per arah)
                ar = ARM[d]
                if ar is None:
                    continue
                Hb5 = A5[d][0]
                if not just[d] and Hb5[t] >= ar['top_b']:
                    st['fg_cancel'] += 1; st['smc_cancel_top'] += 1; ARM[d] = None; continue    # harga sudah menyentuh gap FVG lawan (TP) sebelum MSS -> gugur
                for e in ar['ch'].step(t):
                    if e[0] == 'struct':
                        st['smc_m5_struct'] += 1
                    elif e[0] == 'mss':
                        st['smc_m5_mss'] += 1
                        short = d == 'S'; ch_ = ar['ch']; last = ch_.structs[-1]; new_idx = last['p_new'][0]
                        sl = float(H5[new_idx:t + 1].max()) * (1 + SMC_SL_BUF) if short else float(L5[new_idx:t + 1].min()) * (1 - SMC_SL_BUF)
                        entry = float(C5[t]); sgp = sgn(d); eb = sgp * entry
                        res = nearest_opp(d, ts_t + M5_MS, eb)
                        if res is None:
                            st['fg_notp_entry'] += 1; ARM[d] = None; break
                        tp = sgp * res[0]; tpf = tp_info(d, res[1])
                        ok = (tp < entry < sl) if short else (sl < entry < tp)
                        rr = abs(tp - entry) / abs(entry - sl) if ok else 0.0
                        if not ok or rr < SMC_MIN_RR:
                            st['smc_invalid'] += 1; ARM[d] = None; break
                        sg5 = 1.0 if short else -1.0
                        m5s = [dict(p_old=(int(TS5[s_['p_old'][0]]), sg5 * s_['p_old'][1]), p_new=(int(TS5[s_['p_new'][0]]), sg5 * s_['p_new'][1]),
                                    s=(int(TS5[s_['s'][0]]), sg5 * s_['s'][1]), brk=(int(TS5[s_['brk']]) if s_['brk'] is not None else None)) for s_ in ch_.structs]
                        k_sl = new_idx + int(np.argmax(H5[new_idx:t + 1]) if short else np.argmin(L5[new_idx:t + 1]))
                        other = 'S' if d == 'L' else 'L'
                        newpos = dict(short=short, entry=entry, sl=sl, tp=tp, tp_orig=tp, extended=False, rr=rr, fill_ts=ts_t + M5_MS, mss_ts=ts_t, mss_close=entry,
                                      sl_ts=int(TS5[k_sl]), ar=ar, tp_f=tpf, m5=m5s, new_idx_ts=int(TS5[new_idx]), hedge=bool(SMC_HEDGE and POS[other] is not None))
                        st['fg_hedge'] += 1 if newpos['hedge'] else 0
                        POS[d] = newpos; ARM[d] = None; break
    for d in 'LS':
        if ARM[d] is not None:
            st['smc_pending'] += 1
        if POS[d] is not None:
            POS[d].update(why=None, exit_px=None, exit_ts=None); finished.append(POS[d]); st['smc_open'] += 1
    for p_ in finished:
        dist = abs(p_['entry'] - p_['sl']); short = p_['short']; why = p_['why']; xp = p_.get('exit_px')
        gross = None if why is None else (((p_['entry'] - xp) if short else (xp - p_['entry'])) / dist)
        st['signal'] += 1
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='smcg', entry=p_['entry'], sl=p_['sl'], tp=p_['tp'], rr=p_['rr'], dist=dist,
                          entry_ts=p_['fill_ts'], exit_ts=p_.get('exit_ts'), exit_px=xp, why=why, gross_r=gross, place_ts=p_['fill_ts'],
                          sl_pct=dist / p_['entry'] * 100, tp_pct=abs(p_['tp'] - p_['entry']) / p_['entry'] * 100, smcg=p_))
    cands.sort(key=lambda x: x['entry_ts'])
    return cands, st


def _smcg_block(k, tr):
    g = lambda v: f"{v:.8g}"
    p = tr['smcg']; ar = p['ar']; short = tr['d'] == 'Short'; f = ar['f']
    nm = lambda x: 'bullish' if x == 'L' else 'bearish'
    gross = tr['r'] + tr['fee_r']; tf = p['tp_f']
    exit_lbl = {'TP': 'TP kena (menyentuh gap FVG arah lawan)', 'SL': 'SL kena', 'FVG': 'FVG arah lawan terbentuk (posisi ditutup di close candle H1)'}.get(tr['why'], tr['why'])
    o = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {gross:+.2f}R", f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {exit_lbl}",
         "Mode : FVG to FVG (entry di setiap FVG, TP di gap FVG arah lawan)"]
    if p.get('hedge'):
        o += [f"0. Mode HEDGE : saat entry ini, posisi arah lawan ({'Long' if short else 'Short'}) masih terbuka"]
    o += [f"1. FVG pemicu H1 ({nm(ar['bias'])}) candle 1 / 2 / 3 : {_wib(f['c1'])} / {_wib(f['c2'])} / {_wib(f['c3'])}",
          f"   Gap FVG awal : {g(min(ar['orig_raw']))} sampai {g(max(ar['orig_raw']))}", f"   Sisa gap saat disentuh : {g(min(ar['rem_raw']))} sampai {g(max(ar['rem_raw']))} (sudah termakan {ar['fill'] * 100:.0f}%)",
          f"2. Gap FVG tersentuh (M5) : {_wib(ar['touch_ts'])}"]
    for q, s_ in enumerate(p['m5'], 1):
        o += [f"3.{q} Struktur M5 {q} : P lama {_wib(s_['p_old'][0])} @ {g(s_['p_old'][1])} ditembus P baru {_wib(s_['p_new'][0])} @ {g(s_['p_new'][1])}" + (f" (break close {_wib(s_['brk'])})" if s_['brk'] else ''),
              f"     Swing struktur M5 {q} : {_wib(s_['s'][0])} @ {g(s_['s'][1])}"]
    o += [f"4. MSS M5 (close menembus swing {g(p['m5'][-1]['s'][1])}) : {_wib(p['mss_ts'])}, close {g(p['mss_close'])}",
          f"Entry market (close candle MSS) : {g(tr['entry'])}", f"Entry terisi : {_wib(tr['entry_ts'])}", f"SL (ujung MSS) : {g(tr['sl'])} ({_wib(p['sl_ts'])})",
          f"TP = gap FVG {nm(tf['dir'])} (candle 1 / 2 / 3 : {_wib(tf['c'][0])} / {_wib(tf['c'][1])} / {_wib(tf['c'][2])})", f"   Gap FVG TP awal : {g(min(tf['orig']))} sampai {g(max(tf['orig']))}",
          f"   Sisa gap saat entry : {g(min(tf['gap']))} sampai {g(max(tf['gap']))} (sudah termakan {tf['fill'] * 100:.0f}%)", f"TP (tepi terdekat) : {g(tr['tp'])}",
          f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['sl_pct']:.2f}%", f"Jarak TP : {tr['tp_pct']:.2f}%"]
    dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    o += [f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {g(tr['exit_px'])}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]
    return o


def _smcg_funnel(f):
    return [f"Candle H1 dibaca : {f.get('h1', 0)}", f"FVG H1 terbentuk (disimpan sampai gap habis) : {f.get('fe_fvg', 0)} (bullish {f.get('fe_fvg_bull', 0)}, bearish {f.get('fe_fvg_bear', 0)})",
            f"FVG gap habis (tertutup 100%) : {f.get('fe_filled', 0)}", f"Gap FVG tersentuh -> monitoring M5 : {f.get('fe_trig', 0)}",
            f"  tidak dipantau: tidak ada FVG lawan di depan harga (tanpa target TP) : {f.get('fg_notp_arm', 0)}", f"  gugur: harga sudah menyentuh gap FVG lawan (TP) sebelum MSS : {f.get('fg_cancel', 0)}",
            f"Struktur M5 terbentuk : {f.get('smc_m5_struct', 0)}", f"MSS M5 terbentuk : {f.get('smc_m5_mss', 0)}", f"  tidak entry: FVG lawan hilang saat MSS : {f.get('fg_notp_entry', 0)}",
            f"  dilewati (SL/TP tidak valid atau RR kurang) : {f.get('smc_invalid', 0)}", f"Entry market : {f.get('signal', 0)}", f"  ditutup karena FVG arah lawan terbentuk : {f.get('fg_close_fvg', 0)}",
            f"  entry saat posisi arah lawan masih terbuka (hedge) : {f.get('fg_hedge', 0)}", f"Posisi terbuka di akhir data : {f.get('smc_open', 0)}"]


# ============================================================
# FVG H1 + SUPPORT / RESISTANCE (NS_MODE=fvg_sr, DEFAULT)
# ============================================================
SR_N        = int(os.environ.get('SR_N', '0'))
SR_FRESH    = os.environ.get('SR_FRESH', '1').strip() == '1'
SR_PICK     = os.environ.get('SR_PICK', 'recent').strip().lower()
SR_ENTRY    = os.environ.get('SR_ENTRY', 'both').strip().lower()
SR_TP       = os.environ.get('SR_TP', 'rr').strip().lower()
SR_LOOKBACK = int(os.environ.get('SR_LOOKBACK', '500'))
SR_TTL_H    = int(os.environ.get('SR_TTL_H', '0'))
SR_SL_BUF   = float(os.environ.get('SR_SL_BUFFER_PCT', '0.2')) / 100.0
SR_BODY_SCOPE = os.environ.get('SR_BODY_SCOPE', 'all').strip().lower()   # all = semua body saat mundur | prev = hanya candle tepat sebelum candle 1 FVG
SR_C3_SAME = os.environ.get('SR_C3_SAME', '1').strip() == '1'   # 1 = warna candle 3 FVG harus sama dengan candle 2
SR_PREV_NO_GAP = os.environ.get('SR_PREV_NO_GAP', '1').strip().lower()   # 1/wick = wick 1 candle sebelum candle 1 tidak boleh masuk gap | body = hanya body | 0 = mati
SR_CONFIRM = os.environ.get('SR_CONFIRM', '1').strip() == '1'   # 1 = tunggu sentuh level di H1 -> candle searah -> di-engulfing candle searah
SR_ENG_NEXT = os.environ.get('SR_ENG_NEXT', 'acak').strip().lower()  # bull = candle searah berikutnya (candle lawan di antaranya boleh) | adjacent = harus tepat candle sesudahnya
SR_SL = os.environ.get('SR_SL', 'ext').strip().lower()   # ext = titik terjauh dari candle sentuh s/d engulfing | a = wick candle acuan
SR_ENTRY_AT = os.environ.get('SR_ENTRY_AT', 'close').strip().lower()   # close = close candle yang di-engulfing | wick = ujung wick-nya
SR_ALL = os.environ.get('SR_ALL', '1').strip() == '1'   # 1 = semua support/resistance di area gap dipakai | 0 = hanya yang paling baru
SR_ENG_LEVEL = os.environ.get('SR_ENG_LEVEL', '0').strip() == '1'   # 1 = close engulfing harus di atas resistance (Long) / di bawah support (Short)
SR_CONF_MODE = os.environ.get('SR_CONF_MODE', 'pullback').strip().lower()  # reversal = candle sentuh melawan arah + candle berikutnya searah close di luar level | engulf = cara lama
SR_REV_ENTRY = os.environ.get('SR_REV_ENTRY', 'level').strip().lower()     # level = limit di level (retest) | wick = ujung wick candle sentuh | close = close candle sentuh
SR_TOUCH = os.environ.get('SR_TOUCH', 'wick').strip().lower()   # wall = body boleh masuk level asal close tidak jebol dinding (wick terjauh pasangan S/R), tunggu close keluar level | wick = sentuhan pertama harus wick saja & close di luar level, kalau tidak gugur | any = bebas
SR_BALIK_TOUCH = os.environ.get('SR_BALIK_TOUCH', 'any').strip().lower()  # mode balik: any = sentuhan bebas | close = candle sentuh harus tetap close di sisi jebolan, kalau tidak gugur
SR_BALIK_T1 = os.environ.get('SR_BALIK_T1', 'wick').strip().lower()  # sentuhan pertama: wick = harus wick saja, kalau tidak gugur | wait = tunggu sampai ada yang wick | any = bebas
_SR_LOG = {}


def _sr_confirm(short, i, level, sr_sl, O, H, L, C):
    """Sesudah candle 3 FVG (index i): level tersentuh H1 -> candle searah A -> candle searah B close melewati wick A.
    Return ((touch, a, b), None) atau (None, alasan)."""
    g = -1.0 if short else 1.0
    if SR_CONF_MODE == 'reversal':
        for k in range(i + 1, len(C)):
            if not ((H[k] >= level) if short else (L[k] <= level)):
                continue
            if not g * (C[k] - O[k]) < 0:                     # candle sentuh harus melawan arah
                return None, 'gagal_sentuh'
            n = k + 1
            if n >= len(C):
                return None, 'belum_engulf'
            if g * (C[n] - O[n]) > 0 and g * (C[n] - level) > 0:
                return (k, k, n), None
            return None, 'gagal_next'
        return None, 'belum_sentuh'
    touch = a = None
    for k in range(i + 1, len(C)):
        if touch is None:
            if not ((H[k] >= level) if short else (L[k] <= level)):
                continue
            if SR_TOUCH == 'wick' and not (g * (O[k] - level) > 0 and g * (C[k] - level) > 0):
                return None, 'gagal_wick'
            touch = k
            if SR_CONF_MODE == 'reject':                  # candle penolakan itu sendiri jadi konfirmasi
                return (k, k, k), None
        if g * (C[k] - sr_sl) < 0:                       # H1 close menembus ujung support/resistance -> batal
            return None, 'batal'
        if SR_TOUCH == 'wall' and not g * (C[k] - level) > 0:    # close masih di dalam level: tunggu close keluar
            a = None
            continue
        if SR_CONF_MODE == 'direct':                      # close di luar level = langsung entry
            return (touch, touch, k), None
        searah = g * (C[k] - O[k]) > 0
        if SR_ENG_NEXT == 'acak':                         # candle searah mana pun sesudah sentuhan yang close melewati wick candle tepat sebelumnya
            if k > touch and searah and ((C[k] < L[k - 1]) if short else (C[k] > H[k - 1])):
                return (touch, k - 1, k), None
            continue
        if SR_ENG_NEXT == 'lock' and a is not None:      # candle searah pertama dikunci: hanya 1 candle sesudahnya yang boleh engulfing
            if searah and ((C[k] < L[a]) if short else (C[k] > H[a])):
                return (touch, a, k), None
            return None, 'gagal_engulf'
        if a is not None and searah and ((C[k] < L[a]) if short else (C[k] > H[a])) and (SR_ENG_NEXT != 'adjacent' or k == a + 1) and (not SR_ENG_LEVEL or g * (C[k] - level) > 0):
            return (touch, a, k), None
        if searah:
            a = k                                        # candle searah terbaru jadi acuan engulfing
    return None, ('belum_sentuh' if touch is None else 'belum_engulf')


def _sr_find(short, c1, gap_lo, gap_hi, O, H, L, C):
    """Mundur dari candle sebelum FVG. Return ((level, a, b), None) kalau ketemu support (short) / resistance (long) di dalam gap.
    Kalau lebih dulu ketemu BODY yang menembus gap dan candle itu bukan bagian dari support/resistance yang sah -> setup gagal."""
    g = -1.0 if short else 1.0
    hi = -L if short else H                       # ruang cermin untuk short: selalu mencari 'resistance'
    o_, c_ = g * O, g * C
    lo_gap, hi_gap = sorted((g * gap_lo, g * gap_hi))

    def check(a):
        b = a + 1
        if a < 0 or b >= c1 or not (c_[a] > o_[a] and c_[b] < o_[b]):
            return None
        m = a if hi[a] >= hi[b] else b
        lvl = float(c_[a]) if SR_ENTRY in ('close', 'both') else (float(hi[m]) if SR_ENTRY == 'wick' else float(max(c_[a], o_[b])))
        if SR_ENTRY == 'both' and not (lo_gap <= lvl <= hi_gap):
            lvl = float(hi[m])                         # close di luar gap -> ujung wick S/R yang masuk gap
        if not (lo_gap <= lvl <= hi_gap):
            return None
        if SR_N > 0 and (m - SR_N < 0 or m + SR_N >= c1 or hi[m - SR_N:m + SR_N + 1].max() > hi[m]):
            return None
        if SR_FRESH and b + 1 < c1 and (c_ if SR_ENTRY in ('close', 'both') else hi)[b + 1:c1].max() > lvl:
            return None
        return lvl, a, b

    out = []; seen_a = set(); seen_lvl = set()
    for k in range(c1 - 1, max(-1, c1 - 1 - SR_LOOKBACK), -1):
        sah = False
        for a in (k, k - 1):                      # pasangan yang memuat candle k
            r = check(a)
            if r is not None:
                sah = True
                if a not in seen_a and r[0] not in seen_lvl:
                    seen_a.add(a); seen_lvl.add(r[0]); out.append((g * r[0], r[1], r[2]))
                    if not SR_ALL:
                        return out, None
        if not sah and (SR_BODY_SCOPE != 'prev' or k == c1 - 1) and min(o_[k], c_[k]) < hi_gap and max(o_[k], c_[k]) > lo_gap:
            return out, k                         # body menembus gap dan bukan support/resistance: berhenti mundur
    return out, None


def fvgriset_process(symbol, m5df):
    """Hasil riset: FVG H1 searah EMA200 -> level S/R di gap tersentuh -> FVG M5 memantul searah FVG -> entry market MELAWAN arah itu.
    SL ujung 6 jam terakhir + 0,2%, TP 1:RR."""
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    O5, H5, L5, C5 = (m5df[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    h1 = build_h1(m5df)
    T = h1['ts'].values.astype(np.int64)
    O, H, L, C = (h1[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    ema = h1['close'].astype(float).ewm(span=200, adjust=False).mean().values
    sh = np.full(len(TS5), np.nan); sl_ = np.full(len(TS5), np.nan); last_h = last_l = np.nan      # swing fraktal 2 kiri-kanan
    for k in range(4, len(TS5)):
        j = k - 2
        if H5[j] >= H5[j - 2:k + 1].max():
            last_h = H5[j]
        if L5[j] <= L5[j - 2:k + 1].min():
            last_l = L5[j]
        sh[k] = last_h; sl_[k] = last_l
    st = dict(h1=len(h1), sr_fvg=0, sr_setup=0, sr_open=0, signal=0, r_tren=0, r_sentuh=0, r_konf=0, r_sempit=0, dup=0)
    log = []; _SR_LOG[symbol] = log; sinyal = []
    for i in range(20, len(h1)):
        c1 = i - 2
        if T[i] - T[c1] != 2 * H1_MS:
            continue
        if L[i] > H[c1]:
            g, gap_lo, gap_hi = 1, H[c1], L[i]
        elif H[i] < L[c1]:
            g, gap_lo, gap_hi = -1, H[i], L[c1]
        else:
            continue
        st['sr_fvg'] += 1
        found, _ = _sr_find(g < 0, c1, gap_lo, gap_hi, O, H, L, C)
        for lvl, a, b in found:
            st['sr_setup'] += 1
            ev = dict(t=int(T[c1]), short=g < 0, gap=(float(gap_lo), float(gap_hi)), res=f"level {lvl:.8g}"); log.append(ev)
            t = next((k for k in range(i + 1, len(C)) if ((L[k] <= lvl) if g > 0 else (H[k] >= lvl))), None)
            if t is None:
                st['r_sentuh'] += 1; ev['res'] += ' -> tidak tersentuh'; continue
            if not g * (C[t - 1] - ema[t - 1]) > 0:
                st['r_tren'] += 1; ev['res'] += ' -> FVG tidak searah EMA200'; continue
            wall = min(L[a], L[b]) if g > 0 else max(H[a], H[b])
            j = int(np.searchsorted(TS5, T[t]))
            while j < len(TS5) and not ((L5[j] <= lvl) if g > 0 else (H5[j] >= lvl)):
                j += 1
            hit = None
            for k in range(j, min(j + 288, len(TS5))):                  # maksimal 24 jam
                ref = sh[k - 1] if g > 0 else sl_[k - 1]
                if k > j and g * (C5[k] - ref) > 0 and g * (C5[k] - wall) > 0:
                    break                                               # struktur M5 sudah patah duluan -> tidak dipakai
                if k > j + 2 and ((L5[k] > H5[k - 2]) if g > 0 else (H5[k] < L5[k - 2])) and g * (C5[k] - lvl) > 0:
                    hit = k; break
            if hit is None:
                st['r_konf'] += 1; ev['res'] += ' -> tidak ada FVG M5'; continue
            sinyal.append((hit + 1, -g, lvl, t, hit, i, c1, a, b, gap_lo, gap_hi, ev))
    cands = []; pakai = set()
    for start, d, lvl, t, hit, i, c1, a, b, gap_lo, gap_hi, ev in sorted(sinyal, key=lambda x: x[0]):
        if start >= len(TS5) or (start, d) in pakai:
            st['dup'] += 1; continue
        pakai.add((start, d))
        short = d < 0
        entry = float(C5[hit])
        j0 = int(np.searchsorted(TS5, TS5[hit] + M5_MS - 6 * H1_MS))
        sl = float(H5[j0:start].max()) * (1 + 0.002) if short else float(L5[j0:start].min()) * (1 - 0.002)
        dist = (sl - entry) if short else (entry - sl)
        if dist / entry < 0.005:                                        # SL terlalu rapat: fee memakan hasil
            st['r_sempit'] += 1; continue
        tp = entry - RR * dist if short else entry + RR * dist
        why = xp = xts = None
        for m in range(start, len(TS5)):
            if (H5[m] >= sl) if short else (L5[m] <= sl):
                why, xp = 'SL', sl
            elif (L5[m] <= tp) if short else (H5[m] >= tp):
                why, xp = 'TP', tp
            if why:
                xts = int(TS5[m]) + M5_MS; break
        if why is None:
            st['sr_open'] += 1
        st['signal'] += 1
        ev['res'] += f" -> entry {'Short' if short else 'Long'}, {why or 'masih terbuka'}"
        gross = None if why is None else (((entry - xp) if short else (xp - entry)) / dist)
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='fvg_sr', entry=entry, sl=sl, tp=tp, dist=dist,
                          rr=RR, gross_r=gross, why=why, exit_px=xp, exit_ts=xts, entry_ts=int(TS5[start]), place_ts=int(TS5[start]),
                          c_ts=(int(T[c1]), int(T[c1 + 1]), int(T[i])), gap=(float(gap_lo), float(gap_hi)),
                          riset=dict(bear=d > 0, level=float(lvl), touch=int(T[t]), m5=int(TS5[hit]), sr=(int(T[a]), int(T[b])))))
    return cands, st


BO_N       = int(os.environ.get('BO_N', '48'))            # jumlah candle H1 yang ditembus
BO_ATR     = float(os.environ.get('BO_ATR', '1.5'))        # jarak SL = BO_ATR x ATR14 H1 (minimal 0,5% harga)


SW_PULL   = os.environ.get('SW_PULL', '0').strip() == '1'     # 1 = sesudah sweep tunggu 1 candle H1 melawan arah, baru entry
SW_WAIT_H = int(os.environ.get('SW_WAIT_H', '24'))            # maksimal menunggu candle lawan (jam)


SW_ENGULF = os.environ.get('SW_ENGULF', '0').strip() == '1'   # 1 = close candle sweep harus melewati wick 1 candle sebelumnya (Short: di bawah low, Long: di atas high)


SW_ENTRY  = os.environ.get('SW_ENTRY', 'market').strip().lower()      # sr = limit di resistance/support terdekat | market = entry di close sweep
SW_TTL_H  = int(os.environ.get('SW_TTL_H', '24'))                 # limit dibatalkan kalau belum terisi (jam)
SW_BUF    = float(os.environ.get('SW_SL_BUFFER_PCT', '0.5')) / 100.0


def sweep_sr_process(symbol, m5df):
    """Sweep high/low kemarin -> limit di resistance (Short) / support (Long) terdekat di luar close sweep.
    Resistance = candle bullish lalu bearish, Support = bearish lalu bullish; level = close candle pertama; boleh sudah dijebol.
    Dicari dari candle pembentuk high/low kemarin sampai candle sweep. SL = wick terjauh dari 2 candle itu."""
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float)
    h1 = build_h1(m5df)
    T = h1['ts'].values.astype(np.int64)
    O, H, L, C = (h1[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    day = T // 86400000; jam = (T // H1_MS) % 24
    idx = {}
    for i, d_ in enumerate(day):
        idx.setdefault(int(d_), []).append(i)
    st = dict(h1=len(h1), bo_sinyal=0, bo_lewat=0, sw_nolevel=0, sw_nofill=0, sr_open=0, signal=0)
    _SR_LOG[symbol] = []
    sig = []
    for i in range(200, len(h1)):
        prev = idx.get(int(day[i]) - 1)
        if jam[i] < 8 or not prev:
            continue
        kh = max(prev, key=lambda k: H[k]); kl = min(prev, key=lambda k: L[k])
        d = 0
        if L[i] < L[kl] and C[i] > L[kl]:
            d, k0, ref = 1, kl, L[kl]
        if H[i] > H[kh] and C[i] < H[kh]:
            d, k0, ref = -1, kh, H[kh]
        if d:
            sig.append((i, d, k0, float(ref)))
    st['bo_sinyal'] = len(sig)
    cands = []; bebas = 0
    for n, (i, d, k0, ref) in enumerate(sig):
        short = d < 0
        place = int(T[i]) + H1_MS
        start = int(np.searchsorted(TS5, place))
        if bebas is None or place < bebas or start >= len(TS5):
            st['bo_lewat'] += 1; continue
        best = None
        for a in range(k0, i):                                   # pasangan (a, a+1) sampai candle sweep
            b = a + 1
            bull_a, bull_b = C[a] > O[a], C[b] > O[b]
            if C[a] == O[a] or C[b] == O[b] or bull_a == bull_b or bull_a != short:
                continue
            lvl = float(C[a])
            if (lvl <= C[i]) if short else (lvl >= C[i]):        # Short: harus di atas close sweep; Long: di bawah
                continue
            if best is None or abs(lvl - C[i]) <= abs(best[0] - C[i]):
                best = (lvl, a, b)
        if best is None:
            st['sw_nolevel'] += 1; continue
        entry, a, b = best
        level = entry
        if SW_ENTRY == 'close_sr':                                # entry market di close sweep, resistance/support hanya untuk SL
            entry = float(C[i])
        sl = float(max(H[a], H[b])) * (1 + SW_BUF) if short else float(min(L[a], L[b])) * (1 - SW_BUF)
        dist = max((sl - entry) if short else (entry - sl), 0.005 * entry)      # SL minimal 0,5% harga
        sl = entry + dist if short else entry - dist
        habis = place + SW_TTL_H * H1_MS
        if n + 1 < len(sig):
            habis = min(habis, int(T[sig[n + 1][0]]) + H1_MS)     # sweep baru menggantikan limit lama
        fill = start if SW_ENTRY == 'close_sr' else _first_idx(H5 if short else L5, start, entry, short)
        if fill is None or (SW_ENTRY != 'close_sr' and TS5[fill] >= habis):
            st['sw_nofill'] += 1; continue
        tp = entry - RR * dist if short else entry + RR * dist
        why = xp = xts = None
        for m in range(fill, len(TS5)):
            if (H5[m] >= sl) if short else (L5[m] <= sl):
                why, xp = 'SL', sl
            elif (m > fill or SW_ENTRY == 'close_sr') and ((L5[m] <= tp) if short else (H5[m] >= tp)):
                why, xp = 'TP', tp
            if why:
                xts = int(TS5[m]) + M5_MS; break
        bebas = xts
        if why is None:
            st['sr_open'] += 1
        st['signal'] += 1
        gross = None if why is None else d * (xp - entry) / dist
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='fvg_sr', entry=entry, sl=sl, tp=tp, dist=dist,
                          rr=RR, gross_r=gross, why=why, exit_px=xp, exit_ts=xts, entry_ts=int(TS5[fill]), place_ts=place,
                          sw=dict(candle=int(T[i]), close=float(C[i]), ref=ref, level=level, sr=(int(T[a]), int(T[b])))))
    return cands, st


MO_N   = int(os.environ.get('MO_N', '24'))       # lookback dalam candle H2 (24 = 2 hari, 168 = 14 hari)
MO_ATR = float(os.environ.get('MO_ATR', '3'))      # jarak SL = MO_ATR x ATR14 H2


def momentum_process(symbol, m5df):
    """Sehari sekali (candle H2 jam 00:00 UTC tutup = 09:00 WIB): close lebih tinggi dari MO_N candle H2 lalu -> Long, lebih rendah -> Short.
    Entry market, SL MO_ATR x ATR14 H2, TP 1:RR, satu posisi per coin."""
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float)
    H2 = 2 * H1_MS
    g = m5df.groupby(m5df['ts'] // H2 * H2).agg(o=('open', 'first'), h=('high', 'max'), l=('low', 'min'), c=('close', 'last'), n=('ts', 'size'))
    g = g[g.n == H2 // M5_MS]
    T = g.index.values.astype(np.int64); C = g.c.values.astype(float)
    pc = g.c.shift()
    atr = np.maximum(g.h - g.l, np.maximum((g.h - pc).abs(), (g.l - pc).abs())).rolling(14).mean().values
    st = dict(h1=len(g), bo_sinyal=0, bo_lewat=0, sr_open=0, signal=0)
    _SR_LOG[symbol] = []
    cands = []; bebas = 0
    for i in range(200, len(g)):
        if (T[i] // H1_MS) % 24 != 0 or C[i] == C[i - MO_N] or not atr[i] > 0:
            continue
        d = 1 if C[i] > C[i - MO_N] else -1
        st['bo_sinyal'] += 1
        place = int(T[i]) + H2
        start = int(np.searchsorted(TS5, place))
        if bebas is None or place < bebas or start >= len(TS5):
            st['bo_lewat'] += 1; continue
        short = d < 0; entry = float(C[i]); dist = max(MO_ATR * float(atr[i]), 0.005 * entry)
        sl = entry - d * dist; tp = entry + d * RR * dist
        why = xp = xts = None
        for m in range(start, len(TS5)):
            if (H5[m] >= sl) if short else (L5[m] <= sl):
                why, xp = 'SL', sl
            elif (L5[m] <= tp) if short else (H5[m] >= tp):
                why, xp = 'TP', tp
            if why:
                xts = int(TS5[m]) + M5_MS; break
        bebas = xts
        if why is None:
            st['sr_open'] += 1
        st['signal'] += 1
        gross = None if why is None else d * (xp - entry) / dist
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='fvg_sr', entry=entry, sl=sl, tp=tp, dist=dist,
                          rr=RR, gross_r=gross, why=why, exit_px=xp, exit_ts=xts, entry_ts=int(TS5[start]), place_ts=place,
                          mo=dict(candle=int(T[i]), ref=float(C[i - MO_N]), ubah=float(C[i] / C[i - MO_N] - 1), atr=float(atr[i]))))
    return cands, st


PB_ATR = float(os.environ.get('PB_ATR', '0.75'))   # jarak SL = PB_ATR x ATR14 H4 (minimal 0,5% harga)


def pullback_process(symbol, m5df):
    """H4: EMA50 di atas EMA200, candle bullish menyentuh EMA20 lalu close di atasnya -> Long (Short kebalikannya),
    hanya saat ATR/harga di atas median 100 candle. Entry market, TP 1:RR, satu posisi per coin."""
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float)
    H4 = 4 * H1_MS
    g = m5df.groupby(m5df['ts'] // H4 * H4).agg(o=('open', 'first'), h=('high', 'max'), l=('low', 'min'), c=('close', 'last'), n=('ts', 'size'))
    g = g[g.n == H4 // M5_MS]
    T = g.index.values.astype(np.int64); o, h, l, c = g.o, g.h, g.l, g.c
    e20, e50, e200 = (c.ewm(span=n, adjust=False).mean() for n in (20, 50, 200))
    pc = c.shift()
    atr = np.maximum(h - l, np.maximum((h - pc).abs(), (l - pc).abs())).rolling(14).mean()
    ap = atr / c
    vol = (ap > ap.rolling(100).median()).values
    naik = ((e50 > e200) & (l <= e20) & (c > e20) & (c > o)).values
    turun = ((e50 < e200) & (h >= e20) & (c < e20) & (c < o)).values
    st = dict(h1=len(g), bo_sinyal=0, bo_lewat=0, sr_open=0, signal=0)
    _SR_LOG[symbol] = []
    cands = []; bebas = 0
    for i in range(200, len(g)):
        d = 1 if naik[i] else (-1 if turun[i] else 0)
        if d == 0 or not vol[i]:
            continue
        st['bo_sinyal'] += 1
        place = int(T[i]) + H4
        start = int(np.searchsorted(TS5, place))
        if bebas is None or place < bebas or start >= len(TS5):
            st['bo_lewat'] += 1; continue
        short = d < 0; entry = float(c.values[i]); dist = max(PB_ATR * float(atr.values[i]), 0.005 * entry)
        sl = entry - d * dist; tp = entry + d * RR * dist
        why = xp = xts = None
        for m in range(start, len(TS5)):
            if (H5[m] >= sl) if short else (L5[m] <= sl):
                why, xp = 'SL', sl
            elif (L5[m] <= tp) if short else (H5[m] >= tp):
                why, xp = 'TP', tp
            if why:
                xts = int(TS5[m]) + M5_MS; break
        bebas = xts
        if why is None:
            st['sr_open'] += 1
        st['signal'] += 1
        gross = None if why is None else d * (xp - entry) / dist
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='fvg_sr', entry=entry, sl=sl, tp=tp, dist=dist,
                          rr=RR, gross_r=gross, why=why, exit_px=xp, exit_ts=xts, entry_ts=int(TS5[start]), place_ts=place,
                          pb=dict(candle=int(T[i]), ema20=float(e20.values[i]), atr=float(atr.values[i]))))
    return cands, st


def breakout_process(symbol, m5df):
    if SR_CONF_MODE == 'pullback':
        return pullback_process(symbol, m5df)
    if SR_CONF_MODE == 'momentum':
        return momentum_process(symbol, m5df)
    if SR_CONF_MODE == 'sweep' and SW_ENTRY in ('sr', 'close_sr'):
        return sweep_sr_process(symbol, m5df)
    """H1 close di atas high tertinggi BO_N candle sebelumnya -> Long; di bawah low terendah -> Short.
    Entry market sesudah candle tutup, SL BO_ATR x ATR, TP 1:RR, satu posisi per coin."""
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float)
    h1 = build_h1(m5df)
    T = h1['ts'].values.astype(np.int64)
    hi, lo, cl = h1['high'].astype(float), h1['low'].astype(float), h1['close'].astype(float)
    pc = cl.shift()
    atr = np.maximum(hi - lo, np.maximum((hi - pc).abs(), (lo - pc).abs())).rolling(14).mean().values
    top = hi.rolling(BO_N).max().shift().values
    bot = lo.rolling(BO_N).min().shift().values
    C = cl.values
    sweep = SR_CONF_MODE == 'sweep'
    if sweep:                                               # high/low HARI KEMARIN (hari UTC, mulai 07:00 WIB)
        day = T // 86400000
        d_ = pd.DataFrame(dict(day=day, h=hi.values, l=lo.values)).groupby('day').agg(h=('h', 'max'), l=('l', 'min')).shift()
        top = d_.h.reindex(day).values; bot = d_.l.reindex(day).values
        jam = (T // H1_MS) % 24
    st = dict(h1=len(h1), bo_sinyal=0, bo_lewat=0, sr_open=0, signal=0)
    _SR_LOG[symbol] = []
    tunggu = None; dari_sweep = {}                          # candle entry -> (arah, candle sweep)
    if sweep and SW_PULL:
        o_ = h1['open'].values.astype(float)
        for i in range(200, len(h1)):
            if tunggu is not None:
                d0, k0 = tunggu
                if T[i] - T[k0] > SW_WAIT_H * H1_MS:
                    tunggu = None
                elif d0 * (C[i] - o_[i]) < 0:               # Long menunggu candle bearish, Short menunggu bullish
                    dari_sweep[i] = (d0, k0); tunggu = None
            if jam[i] >= 8:                                 # sweep baru menggantikan yang sedang ditunggu
                if lo.values[i] < bot[i] and C[i] > bot[i]:
                    tunggu = (1, i)
                if hi.values[i] > top[i] and C[i] < top[i]:
                    tunggu = (-1, i)
    cands = []; bebas = 0                                   # waktu posisi sebelumnya selesai
    for i in range(200, len(h1)):                           # 200 candle pertama = pemanasan
        if sweep and SW_PULL:
            d = dari_sweep[i][0] if i in dari_sweep else 0
        elif sweep:                                         # wick menembus level kemarin, close kembali; hanya sesi Eropa/AS
            d = 0
            if jam[i] >= 8:
                if lo.values[i] < bot[i] and C[i] > bot[i]:
                    d = 1
                if hi.values[i] > top[i] and C[i] < top[i]:
                    d = -1
        else:
            d = 1 if C[i] > top[i] else (-1 if C[i] < bot[i] else 0)
        if sweep and SW_ENGULF and d != 0 and not SW_PULL and not ((C[i] > hi.values[i - 1]) if d > 0 else (C[i] < lo.values[i - 1])):
            continue
        if d == 0 or not atr[i] > 0:
            continue
        st['bo_sinyal'] += 1
        place = int(T[i]) + H1_MS
        start = int(np.searchsorted(TS5, place))
        if bebas is None or place < bebas or start >= len(TS5):
            st['bo_lewat'] += 1; continue
        short = d < 0
        sw = dari_sweep[i][1] if i in dari_sweep else i
        entry = float(C[i])
        dist = max(BO_ATR * float(atr[i]), 0.005 * entry)
        sl = entry - d * dist
        tp = entry + d * RR * dist
        why = xp = xts = None
        for m in range(start, len(TS5)):
            if (H5[m] >= sl) if short else (L5[m] <= sl):
                why, xp = 'SL', sl
            elif (L5[m] <= tp) if short else (H5[m] >= tp):
                why, xp = 'TP', tp
            if why:
                xts = int(TS5[m]) + M5_MS; break
        bebas = xts
        if why is None:
            st['sr_open'] += 1
        st['signal'] += 1
        gross = None if why is None else d * (xp - entry) / dist
        cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='fvg_sr', entry=entry, sl=sl, tp=tp, dist=dist,
                          rr=RR, gross_r=gross, why=why, exit_px=xp, exit_ts=xts, entry_ts=int(TS5[start]), place_ts=place,
                          bo=dict(candle=int(T[sw]), lawan=(int(T[i]) if sw != i else None), level=float((top[sw] if short else bot[sw]) if sweep else (bot[i] if short else top[i])), atr=float(atr[i]))))
    return cands, st


def fvgsr_process(symbol, m5df):
    if SR_CONF_MODE in ('breakout', 'sweep', 'momentum', 'pullback'):
        return breakout_process(symbol, m5df)
    if SR_CONF_MODE == 'riset':
        return fvgriset_process(symbol, m5df)
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float)
    h1 = build_h1(m5df)
    T = h1['ts'].values.astype(np.int64)
    O, H, L, C = (h1[x].values.astype(float) for x in ('open', 'high', 'low', 'close'))
    st = dict(h1=len(h1), sr_fvg=0, sr_nolevel=0, sr_body=0, sr_side=0, sr_c3=0, sr_prevgap=0, sr_batal=0, sr_belum_sentuh=0, sr_belum_engulf=0, sr_gagal_engulf=0, sr_gagal_sentuh=0, sr_gagal_wick=0, sr_no_break=0, sr_kurang_sentuh=0, sr_gagal_next=0, sr_konfirmasi=0, sr_setup=0, sr_nofill=0, sr_badtp=0, sr_open=0, signal=0)
    cands = []; log = []; _SR_LOG[symbol] = log
    pakai = set(); st['dup'] = 0
    for i in range(2, len(h1)):
        c1 = i - 2
        if T[i] - T[c1] != 2 * H1_MS:                      # ada jam yang hilang
            continue
        if L[i] > H[c1]:
            short, gap_lo, gap_hi = False, H[c1], L[i]
        elif H[i] < L[c1]:
            short, gap_lo, gap_hi = True, H[i], L[c1]
        else:
            continue
        st['sr_fvg'] += 1
        ev = dict(t=int(T[c1]), short=short, gap=(float(gap_lo), float(gap_hi)), res='tidak ada level di dalam gap'); log.append(ev)
        if SR_C3_SAME and not (C[i] - O[i]) * (C[i - 1] - O[i - 1]) > 0:
            st['sr_c3'] += 1; ev['res'] = 'GAGAL: candle 3 tidak searah dengan candle 2'; continue
        if SR_PREV_NO_GAP != '0':
            p0 = c1 - 1
            if SR_PREV_NO_GAP == 'body':
                masuk = p0 >= 0 and min(O[p0], C[p0]) < gap_hi and max(O[p0], C[p0]) > gap_lo
            else:
                masuk = p0 >= 0 and ((L[p0] < L[c1]) if short else (H[p0] > H[c1]))
            if p0 < 0 or masuk:
                st['sr_prevgap'] += 1; ev['res'] = 'GAGAL: 1 candle sebelum candle 1 masuk ke gap'; continue
        found, blocker = _sr_find(short, c1, gap_lo, gap_hi, O, H, L, C)
        if not found:
            if blocker is not None:
                st['sr_body'] += 1; ev['res'] = f"GAGAL: body candle {_wib(int(T[blocker]))} menembus gap dan bukan {'support' if short else 'resistance'}"
            else:
                st['sr_nolevel'] += 1
            continue
        base = ev
        for no, (entry, a, b) in enumerate(found):
            if no:
                ev = dict(base); log.append(ev)
            ev['res'] = f"level {entry:.8g}"
            sl = float(max(H[a], H[b])) * (1 + SR_SL_BUF) if short else float(min(L[a], L[b])) * (1 - SR_SL_BUF)
            dist = (sl - entry) if short else (entry - sl)
            if dist <= 0:
                st['sr_nolevel'] += 1; continue
            live = float(C[i])                                  # harga saat limit dipasang (close candle 3)
            if (entry <= live) if short else (entry >= live):
                st['sr_side'] += 1; ev['res'] = f"GAGAL: level {entry:.8g} di sisi salah dari harga live {live:.8g}"; continue
            st['sr_setup'] += 1; ev['res'] = f"level {entry:.8g}, SL {sl:.8g}"
            lvl0, sl0 = entry, sl
            place = int(T[i]) + H1_MS
            conf = None
            if SR_CONF_MODE == 'balik':
                g = -1.0 if short else 1.0                     # short = FVG bearish
                brk = None; touches = []; gugur = False
                for k in range(i + 1, len(C)):
                    if brk is None:
                        if g * (C[k] - lvl0) < 0:              # body menjebol level (close masuk)
                            brk = k
                        continue
                    if L[k] <= lvl0 <= H[k]:
                        if SR_BALIK_TOUCH == 'close' and g * (C[k] - lvl0) > 0:
                            gugur = True; break
                        if not touches and SR_BALIK_T1 != 'any' and not (g * (O[k] - lvl0) < 0 and g * (C[k] - lvl0) < 0):
                            if SR_BALIK_T1 == 'wait':
                                continue
                            gugur = True; break                # sentuhan pertama bukan wick saja
                        touches.append(k)
                        if len(touches) == 2:
                            break
                if brk is None:
                    st['sr_no_break'] += 1; ev['res'] += ' -> level tidak pernah dijebol body'; continue
                if gugur or len(touches) < 2:
                    st['sr_kurang_sentuh'] += 1; ev['res'] += ' -> dijebol, tidak sampai 2 sentuhan' + (' (sentuhan tidak sesuai aturan, gugur)' if gugur else ''); continue
                t1, t2 = touches
                tshort = not short                              # entry terbalik dari arah FVG
                if (tshort, t2) in pakai:
                    st['dup'] += 1; ev['res'] += ' -> entry sama dengan level lain'; continue
                entry = float(C[t2])
                sl = float(max(H[t1], H[t2])) * (1 + SR_SL_BUF) if tshort else float(min(L[t1], L[t2])) * (1 - SR_SL_BUF)
                dist = (sl - entry) if tshort else (entry - sl)
                start = int(np.searchsorted(TS5, int(T[t2]) + H1_MS))
                if dist <= 0 or start >= len(TS5):
                    st['sr_badtp'] += 1; continue
                pakai.add((tshort, t2))
                tp = entry - RR * dist if tshort else entry + RR * dist
                why = xp = xts = None
                for m in range(start, len(TS5)):
                    if (H5[m] >= sl) if tshort else (L5[m] <= sl):
                        why, xp = 'SL', sl
                    elif (L5[m] <= tp) if tshort else (H5[m] >= tp):
                        why, xp = 'TP', tp
                    if why:
                        xts = int(TS5[m]) + M5_MS; break
                if why is None:
                    st['sr_open'] += 1
                st['signal'] += 1; st['sr_konfirmasi'] += 1
                gross = None if why is None else (((entry - xp) if tshort else (xp - entry)) / dist)
                ev['res'] += f" -> dijebol, 2 sentuhan, entry {'Short' if tshort else 'Long'}, {why or 'masih terbuka'}"
                cands.append(dict(symbol=symbol, sup=not tshort, d='Short' if tshort else 'Long', mode='fvg_sr', entry=entry, sl=sl, tp=tp, dist=dist,
                                  rr=RR, gross_r=gross, why=why, exit_px=xp, exit_ts=xts, entry_ts=int(TS5[start]), place_ts=int(T[t2]) + H1_MS,
                                  c_ts=(int(T[c1]), int(T[c1 + 1]), int(T[i])), gap=(float(gap_lo), float(gap_hi)), sr_ts=(int(T[a]), int(T[b])),
                                  sr_hl=((float(H[a]), float(L[a])), (float(H[b]), float(L[b]))),
                                  balik=dict(bear=short, level=lvl0, brk=(int(T[brk]), float(C[brk])),
                                             t=[(int(T[x]), float(H[x]), float(L[x]), float(C[x])) for x in touches])))
                continue
            if SR_CONFIRM:
                dinding = float(max(H[a], H[b])) if short else float(min(L[a], L[b]))
                got, why_no = _sr_confirm(short, i, lvl0, dinding if SR_TOUCH == 'wall' else sl0, O, H, L, C)
                if got is None:
                    st['sr_' + why_no] += 1
                    ev['res'] += {'batal': ' -> gugur: H1 close menjebol dinding', 'belum_sentuh': ' -> level tidak tersentuh', 'belum_engulf': ' -> tersentuh, belum ada engulfing', 'gagal_engulf': ' -> gugur: candle setelah candle kunci tidak engulfing', 'gagal_sentuh': ' -> gugur: candle sentuh tidak melawan arah', 'gagal_wick': ' -> gugur: sentuhan bukan wick saja', 'gagal_next': ' -> gugur: candle berikutnya tidak searah / tidak close di luar level'}[why_no]
                    continue
                tc, a_, b_ = got
                if (short, b_) in pakai:                    # engulfing yang sama dari level lain = satu entry
                    st['dup'] += 1; ev['res'] += ' -> entry sama dengan level lain'; continue
                pakai.add((short, b_))
                if SR_CONF_MODE == 'direct':
                    entry = float(C[b_])
                elif SR_CONF_MODE in ('reversal', 'reject'):
                    entry = float(lvl0) if SR_REV_ENTRY == 'level' else (float(C[a_]) if SR_REV_ENTRY == 'close' else float(L[a_] if short else H[a_]))
                    if (entry <= C[b_]) if short else (entry >= C[b_]):     # limit harus di sisi yang benar dari harga live
                        st['sr_side'] += 1; ev['res'] += ' -> GAGAL: entry di sisi salah dari harga live'; continue
                else:
                    entry = float(C[a_]) if SR_ENTRY_AT != 'wick' else float(L[a_] if short else H[a_])
                s0 = a_ if SR_SL == 'a' else tc
                sl = float(H[s0:b_ + 1].max() if SR_SL != 'a' else H[a_]) * (1 + SR_SL_BUF) if short else float(L[s0:b_ + 1].min() if SR_SL != 'a' else L[a_]) * (1 - SR_SL_BUF)
                dist = (sl - entry) if short else (entry - sl)
                if dist <= 0:
                    st['sr_badtp'] += 1; continue
                place = int(T[b_]) + H1_MS
                conf = dict(level=lvl0, touch=int(T[tc]), a=int(T[a_]), a_hl=(float(H[a_]), float(L[a_])), a_close=float(C[a_]), b=int(T[b_]), b_close=float(C[b_]))
                st['sr_konfirmasi'] += 1; ev['res'] += f" -> entry {_wib(int(T[b_]))}, entry {entry:.8g}, SL {sl:.8g}"
            start = int(np.searchsorted(TS5, place))
            fill = (start if start < len(TS5) else None) if SR_CONF_MODE == 'direct' else _first_idx(H5 if short else L5, start, entry, short)
            if fill is None or (SR_TTL_H > 0 and TS5[fill] >= place + SR_TTL_H * H1_MS):
                st['sr_nofill'] += 1; ev['res'] += ' -> tidak terisi'; continue
            if SR_TP == 'ext':
                ext = float(L[i]) if short else float(H[i])
                if fill > start:
                    ext = min(ext, float(L5[start:fill].min())) if short else max(ext, float(H5[start:fill].max()))
                tp = ext
            else:
                tp = entry - RR * dist if short else entry + RR * dist
            if (tp >= entry) if short else (tp <= entry):
                st['sr_badtp'] += 1; continue
            why = xp = xts = None
            for k in range(fill, len(TS5)):                    # candle terisi: hanya SL yang dicek (urutan di dalam candle tidak diketahui)
                if (H5[k] >= sl) if short else (L5[k] <= sl):
                    why, xp = 'SL', sl
                elif (k > fill or SR_CONF_MODE == 'direct') and ((L5[k] <= tp) if short else (H5[k] >= tp)):
                    why, xp = 'TP', tp
                if why:
                    xts = int(TS5[k]) + M5_MS; break
            if why is None:
                st['sr_open'] += 1
            st['signal'] += 1
            gross = None if why is None else (((entry - xp) if short else (xp - entry)) / dist)
            ev['res'] += f" -> terisi, {why or 'masih terbuka'}"
            cands.append(dict(symbol=symbol, sup=not short, d='Short' if short else 'Long', mode='fvg_sr', entry=entry, sl=sl, tp=tp, dist=dist,
                              rr=abs(tp - entry) / dist, gross_r=gross, why=why, exit_px=xp, exit_ts=xts, entry_ts=int(TS5[fill]), place_ts=place,
                              c_ts=(int(T[c1]), int(T[c1 + 1]), int(T[i])), gap=(float(gap_lo), float(gap_hi)), sr_ts=(int(T[a]), int(T[b])),
                              sr_hl=((float(H[a]), float(L[a])), (float(H[b]), float(L[b]))), conf=conf))
    return cands, st


def _sr_conf_lines(tr):
    c = tr.get('conf')
    if not c:
        return []
    return [f"Level S/R : {c['level']:.8g}", f"Level tersentuh (H1) : {_wib(c['touch'])}",
            f"{'Candle sentuh' if SR_CONF_MODE in ('reversal', 'direct') else 'Candle acuan'} : {_wib(c['a'])}, high {c['a_hl'][0]:.8g}, low {c['a_hl'][1]:.8g}, close {c['a_close']:.8g}",
            f"{'Candle entry (close di luar level)' if SR_CONF_MODE == 'direct' else 'Candle konfirmasi' if SR_CONF_MODE == 'reversal' else 'Candle engulfing'} : {_wib(c['b'])}, close {c['b_close']:.8g}"]


def _sr_balik_block(k, tr):
    b = tr['balik']; nm = 'Support' if b['bear'] else 'Resistance'
    (h1_, l1_), (h2_, l2_) = tr['sr_hl']
    dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    out = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['r'] + tr['fee_r']:+.2f}R",
           f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena",
           f"FVG {'bearish' if b['bear'] else 'bullish'} candle 1 : {_wib(tr['c_ts'][0])}", f"Gap FVG : {tr['gap'][0]:.8g} sampai {tr['gap'][1]:.8g}",
           f"{nm} candle 1 : {_wib(tr['sr_ts'][0])}, high {h1_:.8g}, low {l1_:.8g}", f"{nm} candle 2 : {_wib(tr['sr_ts'][1])}, high {h2_:.8g}, low {l2_:.8g}",
           f"Level : {b['level']:.8g}", f"Jebol body : {_wib(b['brk'][0])}, close {b['brk'][1]:.8g}"]
    for n, (ts, hi, lo, cl) in enumerate(b['t'], 1):
        out.append(f"Sentuhan {n} : {_wib(ts)}, high {hi:.8g}, low {lo:.8g}, close {cl:.8g}")
    return out + [f"Entry market : {_wib(tr['entry_ts'])}", f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}",
                  f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%", f"Exit waktu : {_wib(tr['exit_ts'])}",
                  f"Exit harga : {tr['exit_px']:.8g}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _sr_riset_block(k, tr):
    r = tr['riset']; dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    nm = 'Support' if r['bear'] else 'Resistance'
    return [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['r'] + tr['fee_r']:+.2f}R",
            f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena", f"FVG {'bearish' if r['bear'] else 'bullish'} candle 1 : {_wib(tr['c_ts'][0])}",
            f"Gap FVG : {tr['gap'][0]:.8g} sampai {tr['gap'][1]:.8g}", f"{nm} (2 candle) : {_wib(r['sr'][0])} dan {_wib(r['sr'][1])}", f"Level : {r['level']:.8g}",
            f"Level tersentuh (H1) : {_wib(r['touch'])}", f"FVG M5 konfirmasi : {_wib(r['m5'])}", f"Entry market : {_wib(tr['entry_ts'])}",
            f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}", f"RR rencana : 1:{tr['rr']:.2f}",
            f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%", f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {tr['exit_px']:.8g}",
            f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _sr_bo_block(k, tr):
    b = tr['bo']; dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    return [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['r'] + tr['fee_r']:+.2f}R",
            f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena", f"{'Candle sweep' if SR_CONF_MODE == 'sweep' else 'Candle breakout'} (H1) : {_wib(b['candle'])}",
            (f"{'High' if tr['d'] == 'Short' else 'Low'} kemarin : {b['level']:.8g}" if SR_CONF_MODE == 'sweep' else f"{'Low terendah' if tr['d'] == 'Short' else 'High tertinggi'} {BO_N} candle : {b['level']:.8g}"), *([f"Candle lawan arah (H1) : {_wib(b['lawan'])}"] if b.get('lawan') else []), f"ATR14 : {b['atr']:.8g}",
            f"Entry market : {_wib(tr['entry_ts'])}", f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}",
            f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%", f"Exit waktu : {_wib(tr['exit_ts'])}",
            f"Exit harga : {tr['exit_px']:.8g}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _sr_sw_block(k, tr):
    w = tr['sw']; dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000); short = tr['d'] == 'Short'
    nm = 'Resistance' if short else 'Support'
    return [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['r'] + tr['fee_r']:+.2f}R",
            f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena", f"Candle sweep (H1) : {_wib(w['candle'])}",
            f"{'High' if short else 'Low'} kemarin : {w['ref']:.8g}", f"Close sweep : {w['close']:.8g}",
            f"{nm} (2 candle) : {_wib(w['sr'][0])} dan {_wib(w['sr'][1])}", f"Level {nm.lower()} : {w['level']:.8g}",
            f"{'Entry market' if SW_ENTRY == 'close_sr' else 'Limit terisi'} : {_wib(tr['entry_ts'])}", f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}",
            f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%", f"Exit waktu : {_wib(tr['exit_ts'])}",
            f"Exit harga : {tr['exit_px']:.8g}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _sr_mo_block(k, tr):
    w = tr['mo']; dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    return [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['r'] + tr['fee_r']:+.2f}R",
            f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena", f"Perubahan harga {MO_N // 12} hari : {w['ubah'] * 100:+.1f}%", f"ATR14 H2 : {w['atr']:.8g}",
            f"Entry market : {_wib(tr['entry_ts'])}", f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}",
            f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%", f"Exit waktu : {_wib(tr['exit_ts'])}",
            f"Exit harga : {tr['exit_px']:.8g}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _sr_pb_block(k, tr):
    w = tr['pb']; dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    return [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['r'] + tr['fee_r']:+.2f}R",
            f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena", f"Candle pullback (H4) : {_wib(w['candle'])}", f"EMA20 H4 : {w['ema20']:.8g}",
            f"ATR14 H4 : {w['atr']:.8g}", f"Entry market : {_wib(tr['entry_ts'])}", f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}",
            f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%", f"Exit waktu : {_wib(tr['exit_ts'])}",
            f"Exit harga : {tr['exit_px']:.8g}", f"Lama posisi : {dm // 60}j {dm % 60}m", f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _sr_block(k, tr):
    if tr.get('pb'):
        return _sr_pb_block(k, tr)
    if tr.get('mo'):
        return _sr_mo_block(k, tr)
    if tr.get('sw'):
        return _sr_sw_block(k, tr)
    if tr.get('bo'):
        return _sr_bo_block(k, tr)
    if tr.get('riset'):
        return _sr_riset_block(k, tr)
    if tr.get('balik'):
        return _sr_balik_block(k, tr)
    nm = 'Support' if tr['d'] == 'Short' else 'Resistance'
    (h1_, l1_), (h2_, l2_) = tr['sr_hl']
    dm = int((tr['exit_ts'] - tr['entry_ts']) / 60000)
    return [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['r'] + tr['fee_r']:+.2f}R",
            f"Fee : {-tr['fee_r']:+.2f}R", f"Exit oleh : {tr['why']} kena",
            f"FVG {'bearish' if tr['d'] == 'Short' else 'bullish'} candle 1 : {_wib(tr['c_ts'][0])}", f"FVG candle 2 : {_wib(tr['c_ts'][1])}", f"FVG candle 3 : {_wib(tr['c_ts'][2])}",
            f"Gap FVG : {tr['gap'][0]:.8g} sampai {tr['gap'][1]:.8g}",
            f"{nm} candle 1 : {_wib(tr['sr_ts'][0])}, high {h1_:.8g}, low {l1_:.8g}", f"{nm} candle 2 : {_wib(tr['sr_ts'][1])}, high {h2_:.8g}, low {l2_:.8g}",
            *(_sr_conf_lines(tr)), f"{'Entry market' if SR_CONF_MODE == 'direct' else 'Limit dipasang'} : {_wib(tr['place_ts'])}", f"Limit terisi : {_wib(tr['entry_ts'])}", f"Entry : {tr['entry']:.8g}",
            f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}", f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%",
            f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {tr['exit_px']:.8g}", f"Lama posisi : {dm // 60}j {dm % 60}m",
            f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _sr_funnel(f):
    if SR_CONF_MODE == 'sweep' and SW_ENTRY in ('sr', 'close_sr'):
        return [f"Candle H1 dibaca : {f.get('h1', 0)}", f"Candle sweep : {f.get('bo_sinyal', 0)}", f"Dilewati (masih ada posisi) : {f.get('bo_lewat', 0)}",
                f"Tidak ada support/resistance di luar close sweep : {f.get('sw_nolevel', 0)}", f"Limit tidak terisi : {f.get('sw_nofill', 0)}",
                f"Entry : {f.get('signal', 0)}", f"Masih terbuka di akhir data : {f.get('sr_open', 0)}"]
    if SR_CONF_MODE in ('breakout', 'sweep', 'momentum', 'pullback'):
        return [f"Candle H1 dibaca : {f.get('h1', 0)}", f"Candle sinyal : {f.get('bo_sinyal', 0)}", f"Dilewati (masih ada posisi di coin itu) : {f.get('bo_lewat', 0)}",
                f"Entry : {f.get('signal', 0)}", f"Masih terbuka di akhir data : {f.get('sr_open', 0)}"]
    if SR_CONF_MODE == 'riset':
        return [f"Candle H1 dibaca : {f.get('h1', 0)}", f"FVG H1 ditemukan : {f.get('sr_fvg', 0)}", f"Level S/R di dalam gap : {f.get('sr_setup', 0)}",
                f"Level tidak tersentuh : {f.get('r_sentuh', 0)}", f"FVG tidak searah EMA200 : {f.get('r_tren', 0)}", f"Tidak ada FVG M5 : {f.get('r_konf', 0)}",
                f"Sinyal kembar : {f.get('dup', 0)}", f"SL terlalu rapat (<0,5%) : {f.get('r_sempit', 0)}", f"Entry : {f.get('signal', 0)}",
                f"Masih terbuka di akhir data : {f.get('sr_open', 0)}"]
    return [f"Candle H1 dibaca : {f.get('h1', 0)}", f"FVG H1 ditemukan : {f.get('sr_fvg', 0)}", f"Gagal: candle 3 tidak searah dengan candle 2 : {f.get('sr_c3', 0)}", f"Gagal: 1 candle sebelum candle 1 masuk gap : {f.get('sr_prevgap', 0)}", f"Gagal: body menembus gap dan bukan support/resistance : {f.get('sr_body', 0)}", f"Gagal: level di sisi salah dari harga live : {f.get('sr_side', 0)}", f"Tanpa support/resistance di dalam gap : {f.get('sr_nolevel', 0)}",
            f"Setup (level ditemukan) : {f.get('sr_setup', 0)}", f"Level tidak pernah dijebol body : {f.get('sr_no_break', 0)}", f"Dijebol tapi tidak sampai 2 sentuhan : {f.get('sr_kurang_sentuh', 0)}", f"Level tidak tersentuh : {f.get('sr_belum_sentuh', 0)}", f"Gugur: H1 close menjebol dinding : {f.get('sr_batal', 0)}", f"Gugur: sentuhan bukan wick saja / close tidak di luar level : {f.get('sr_gagal_wick', 0)}", f"Gugur: candle sentuh tidak melawan arah : {f.get('sr_gagal_sentuh', 0)}", f"Gugur: candle berikutnya tidak searah / tidak close di luar level : {f.get('sr_gagal_next', 0)}", f"Gugur: candle setelah candle kunci tidak engulfing : {f.get('sr_gagal_engulf', 0)}", f"Tersentuh, belum ada engulfing : {f.get('sr_belum_engulf', 0)}", f"Entry terkonfirmasi : {f.get('sr_konfirmasi', 0)}", f"Limit tidak terisi : {f.get('sr_nofill', 0)}", f"TP tidak valid : {f.get('sr_badtp', 0)}",
            f"Limit terisi : {f.get('signal', 0)}", f"Masih terbuka di akhir data : {f.get('sr_open', 0)}"]


def _sr_struct_txt(only=None):
    if SR_CONF_MODE in ('breakout', 'sweep', 'momentum', 'pullback'):
        return 'Mode breakout tidak memakai FVG. Lihat daftar trade.'.encode('utf-8')
    o = ["DAFTAR FVG H1 dan support/resistance di dalam gap. Waktu = WIB (jam buka candle 1 FVG).", ""]
    for sy in ([only] if only else list(_SR_LOG)):
        for q, e in enumerate(_SR_LOG.get(sy, []), 1):
            o += [f"FVG : {q}", f"Coin : {sy}", f"Jenis : {'bearish' if e['short'] else 'bullish'}", f"Candle 1 : {_wib(e['t'])}",
                  f"Gap : {e['gap'][0]:.8g} sampai {e['gap'][1]:.8g}", f"Hasil : {e['res']}", ""]
    return '\n'.join(o).encode('utf-8')


def process_coin(symbol, m5df):
    if NS_MODE == 'fvg_sr':
        return fvgsr_process(symbol, m5df)
    if NS_MODE == 'smc_simple':
        return (smcg_process if SMC_ENGINE == 'fvg2' else (smcf_process if SMC_ENGINE == 'fvg' else smc_process))(symbol, m5df)
    if NS_MODE == 'range_h1':
        return rangeh1_process(symbol, m5df)
    m5df = m5df.sort_values('ts').reset_index(drop=True)
    TS5 = m5df['ts'].values.astype(np.int64)
    H5 = m5df['high'].values.astype(float); L5 = m5df['low'].values.astype(float); C5 = m5df['close'].values.astype(float)
    n5 = len(TS5)
    h1 = build_h1(m5df)
    ts = h1['ts'].values.astype(np.int64)
    o = h1['open'].values.astype(float); h = h1['high'].values.astype(float)
    l = h1['low'].values.astype(float); c = h1['close'].values.astype(float)
    n = len(c)
    st = dict(fb_wickonly=0, fb_pair=0, fb_pair_noL=0, fb_sweep=0, fb_closebreak=0, fb_nosweep=0, fb_bos=0, fb_invalid=0, fb_trigger=0, fb_cancel=0, fb_nofill=0, no_bos=0, bos_gagal=0, tp_invalid=0, no_bo=0, expired=0, level=0, level_valid=0, breakout=0, no_mss1=0, mss1=0, no_touch=0, touch=0, no_mss2=0, signal=0, dup=0)
    cands = []
    r1_cache = {}; r2_cache = {}
    if NS_MODE == 'bias_sweep':
        ts_, o_, h_, l_, c_ = _tf_arrays(m5df, BS_TF)
        _ev = []
        _res = biassweep_signals(symbol, ts_, o_, h_, l_, c_, st, (TS5, m5df['open'].values.astype(float), H5, L5, C5), _ev)
        _STRUCT_EV[symbol] = dict(ev=_ev, first=int(ts_[0]), last=int(ts_[-1]) + BS_TF * 60000, n=len(ts_))
        return _res, st
    if NS_MODE == 'mss_flip':
        if MF_TF == 5:
            return mssflip_signals(symbol, TS5, H5, L5, C5, st, m5df['open'].values.astype(float)), st
        step = MF_TF * 60000; g = (TS5 // step)
        tf = m5df.assign(_g=g).groupby('_g').agg(ts=('ts', 'first'), open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), n=('ts', 'count'))
        tf = tf[tf['n'] == MF_TF // 5].reset_index(drop=True)          # hanya candle TF yang lengkap
        tf['ts'] = (tf['ts'] // step) * step
        return mssflip_signals(symbol, tf['ts'].values.astype(np.int64), tf['high'].values.astype(float), tf['low'].values.astype(float),
                               tf['close'].values.astype(float), st, tf['open'].values.astype(float)), st
    if NS_MODE == 'fibo_bos':
        cands.extend(fibo_signals(symbol, TS5, H5, L5, C5, st, m5df['open'].values.astype(float)))
    if NS_MODE == 'mss_only':
        # M5 saja: cari MSS berurutan per arah; setelah MSS di candle t, pencarian MSS berikutnya (arah sama) mulai dari t
        for sup in (True, False):
            s = 0
            while s + 2 < n5:
                stop = min(n5, s + MSS_WINDOW)
                r = _ns_find_mss(sup, s, stop, H5, L5, C5)
                if r is None:
                    if stop >= n5:
                        break
                    s += max(1, MSS_WINDOW // 3); continue
                t, P = r[0], r[1]
                t_ent = t; bos_info = None
                if NS_BOS:
                    # jangan langsung entry: tunggu BOS. SH1 (swing ref MSS) tertembus SH2, SH2 tertembus SH3 = BOS. SL = swing low (Short: swing high) BOS
                    rb = _ns_find_bos(sup, s, t, P, r[2], None, min(n5, t + MSS_WINDOW), H5, L5)
                    if rb is None:
                        st['no_bos'] += 1; s = t; continue
                    if rb[0] == 'gagal':
                        st['bos_gagal'] += 1; s = max(rb[1], t + 1); continue
                    bos_info = rb[1]; t_ent = bos_info['conf']
                    if t_ent >= n5:
                        s = t; continue
                    entry = float(C5[t_ent]); sl = float(L5[bos_info['sl']] if sup else H5[bos_info['sl']])
                else:
                    entry = float(C5[t]); sl = float(L5[P] if sup else H5[P])
                dist = (entry - sl) if sup else (sl - entry)
                s = t
                if dist <= 0:
                    continue
                p_start = None
                if NS_TP == 'struct1':
                    tpv, p_start = tp_first_structure(sup, r[4], P, H5, L5)
                    if tpv is None or ((tpv <= entry) if sup else (tpv >= entry)):
                        st['tp_invalid'] += 1; continue
                    tp = tpv; rr_ = abs(tp - entry) / dist
                else:
                    tp = entry + RR * dist if sup else entry - RR * dist; rr_ = RR
                st['signal'] += 1
                cands.append(dict(symbol=symbol, sup=sup, d='Long' if sup else 'Short', mode='mss_only', p1=int(TS5[r[4]]), pstart=(int(TS5[p_start]) if p_start is not None else None), lvl=0.0, formed=None, bo=None, mss1=None,
                                  acuan=None, touch=None, mss=int(TS5[t]), bo_m5=None, bi_m5=None, ptime=int(TS5[P]), entry=entry, sl=sl, tp=tp,
                                  rr=rr_, dist=dist, t=t_ent, entry_ts=int(TS5[t_ent]),
                                  sh2=(int(TS5[bos_info['sh2']]) if bos_info else None), sh3=(int(TS5[bos_info['sh3']]) if bos_info else None),
                                  bos_conf=(int(TS5[bos_info['conf']]) if bos_info else None), sl_swing=(int(TS5[bos_info['sl']]) if bos_info else None)))
    for i in range(0, (n - 2) if NS_MODE not in ('mss_only', 'fibo_bos') else 0):
        for sup in (True, False):
            if sup and not (c[i] < o[i] and c[i + 1] > o[i + 1]):
                continue
            if (not sup) and not (c[i] > o[i] and c[i + 1] < o[i + 1]):
                continue
            lvl = min(l[i], l[i + 1]) if sup else max(h[i], h[i + 1])
            st['level'] += 1
            start = i + 2
            if NS_LV_N > 0:
                # ujung wick terpanjang antara c1/c2 (Support: low terendah, Resisten: high tertinggi)
                if sup:
                    m = i if l[i] <= l[i + 1] else i + 1
                else:
                    m = i if h[i] >= h[i + 1] else i + 1
                if m - NS_LV_N < 0 or m + NS_LV_N >= n:
                    continue
                if sup:
                    left = l[m - NS_LV_N:m]; right = l[m + 1:m + 1 + NS_LV_N]
                    bad = (left <= lvl).any() or (right <= lvl).any() if NS_LV_EQUAL == 'invalid' else (left < lvl).any() or (right < lvl).any()
                else:
                    left = h[m - NS_LV_N:m]; right = h[m + 1:m + 1 + NS_LV_N]
                    bad = (left >= lvl).any() or (right >= lvl).any() if NS_LV_EQUAL == 'invalid' else (left > lvl).any() or (right > lvl).any()
                if bad:
                    continue
                start = m + NS_LV_N + 1        # level baru pasti setelah N candle kanan close
            st['level_valid'] += 1
            k = None; t1 = None; acuan = float(lvl)
            if NS_MODE == 'touch':
                # level langsung jadi acuan: tersentuh di M5 -> langsung cari MSS -> entry
                if start >= n:
                    continue
                js = int(np.searchsorted(TS5, ts[start]))             # M5 pertama setelah level terkonfirmasi
                rest = (L5[js:] <= lvl) if sup else (H5[js:] >= lvl)
                tt = np.flatnonzero(rest)
                if len(tt) == 0:
                    st['no_touch'] += 1; continue
                jt = js + int(tt[0]); st['touch'] += 1
                if jt + 2 >= n5:
                    continue
                keyt = ('t', sup, jt)
                if keyt not in r2_cache:
                    r2_cache[keyt] = _ns_find_mss(sup, jt, n5, H5, L5, C5)
                r2 = r2_cache[keyt]
            else:
                seg = c[start:]
                hit = np.flatnonzero(seg < lvl) if sup else np.flatnonzero(seg > lvl)
                if len(hit) == 0:
                    continue
                k = start + int(hit[0]); st['breakout'] += 1
                tj0 = int(np.searchsorted(TS5, ts[k] + H1_MS)) - 1        # candle M5 terakhir di dalam candle break-out
                if tj0 < 0 or tj0 + 2 >= n5:
                    continue
                key1 = (sup, tj0)
                if key1 not in r1_cache:
                    r1_cache[key1] = _ns_find_mss(sup, tj0, n5, H5, L5, C5)
                r1 = r1_cache[key1]
                if r1 is None:
                    st['no_mss1'] += 1; continue
                st['mss1'] += 1
                t1, P1 = r1[0], r1[1]
                acuan = float(L5[P1] if sup else H5[P1])
                key2 = (sup, t1, P1)
                if key2 not in r2_cache:
                    rest = (L5[t1 + 1:] <= acuan) if sup else (H5[t1 + 1:] >= acuan)
                    tt = np.flatnonzero(rest)
                    if len(tt) == 0:
                        r2_cache[key2] = ('no_touch', None, None)
                    else:
                        jt = t1 + 1 + int(tt[0])
                        r2_cache[key2] = ('ok', jt, _ns_find_mss(sup, jt, n5, H5, L5, C5) if jt + 2 < n5 else None)
                tag, jt, r2 = r2_cache[key2]
                if tag == 'no_touch':
                    st['no_touch'] += 1; continue
                st['touch'] += 1
            if r2 is None:
                st['no_mss2'] += 1; continue
            t, P = r2[0], r2[1]
            mss_t = t; bo_i = None; bi_i = None; tp_far = None
            if NS_ENTRY == 'bo_bi':
                # tunggu ujung MSS (P) break-out (body M5 close menembus keluar), lalu break-in (close kembali ke dalam) maks NS_EXPIRE_MIN menit
                tip = float(L5[P] if sup else H5[P])
                kb = ('bb', sup, mss_t, P)
                if kb not in r2_cache:
                    bo_i = _first_close(sup, C5, mss_t + 1, tip, outside=True)
                    bi_i = None
                    if bo_i is not None:
                        lim = min(n5, bo_i + 1 + max(1, int(np.ceil(NS_EXPIRE_MIN / 5.0))))
                        seg = C5[bo_i + 1:lim]
                        w = np.flatnonzero(seg > tip) if sup else np.flatnonzero(seg < tip)
                        bi_i = (bo_i + 1 + int(w[0])) if len(w) else None
                    r2_cache[kb] = (bo_i, bi_i)
                bo_i, bi_i = r2_cache[kb]
                if bo_i is None:
                    st['no_bo'] += 1; continue
                if bi_i is None:
                    st['expired'] += 1; continue
                t = bi_i
                sl = float(L5[bo_i:bi_i + 1].min() if sup else H5[bo_i:bi_i + 1].max())   # pergerakan terjauh di luar MSS (break-out s/d break-in)
                tp_far = float(H5[mss_t:bo_i + 1].max() if sup else L5[mss_t:bo_i + 1].min())   # pergerakan terjauh dari MSS sebelum ujung MSS break-out
            else:
                sl = float(L5[P] if sup else H5[P])
            entry = float(C5[t])
            dist = (entry - sl) if sup else (sl - entry)
            if dist <= 0:
                continue
            p_start = None
            if NS_TP == 'struct1':
                tpv, p_start = tp_first_structure(sup, r2[4], P, H5, L5)
                if tpv is None or ((tpv <= entry) if sup else (tpv >= entry)):
                    st['tp_invalid'] += 1; continue
                tp = tpv; rr = abs(tp - entry) / dist
            elif NS_ENTRY == 'bo_bi' and NS_TP == 'far':
                tp = tp_far
                if (tp <= entry) if sup else (tp >= entry):
                    st['tp_invalid'] += 1; continue          # entry sudah di luar/di atas titik terjauh -> tidak ada ruang TP
                rr = abs(tp - entry) / dist
            else:
                tp = entry + RR * dist if sup else entry - RR * dist
                rr = RR
            st['signal'] += 1
            cands.append(dict(symbol=symbol, sup=sup, d='Long' if sup else 'Short', lvl=float(lvl), formed=int(ts[i + 1]),
                              bo=(int(ts[k]) if k is not None else None), mss1=(int(TS5[t1]) if t1 is not None else None), acuan=acuan, touch=int(TS5[jt]), mss=int(TS5[mss_t]),
                              bo_m5=(int(TS5[bo_i]) if bo_i is not None else None), bi_m5=(int(TS5[bi_i]) if bi_i is not None else None),
                              ptime=int(TS5[P]), entry=entry, sl=sl, tp=tp, rr=rr, dist=dist, t=t, entry_ts=int(TS5[t]), p1=int(TS5[r2[4]]), pstart=(int(TS5[p_start]) if p_start is not None else None)))
    cands.sort(key=lambda x: (x['t'], x['lvl'] or 0.0))
    seen = set(); uniq = []
    for cd in cands:
        key = (cd['d'], cd['t'])
        if key in seen:
            st['dup'] += 1; continue
        seen.add(key); uniq.append(cd)
    for cd in uniq:
        ex = cd.get('ex_override') or find_exit(cd['sup'], cd['t'], cd['sl'], cd['tp'], H5, L5)
        if ex is None:
            cd['exit_ts'] = None; cd['why'] = None; cd['exit_px'] = None
        else:
            cd['exit_ts'] = int(TS5[ex[0]]); cd['exit_px'] = ex[1]; cd['why'] = ex[2]
    return uniq, st

# ============================================================
# SIMULASI GABUNGAN (1 balance, semua koin)
# ============================================================
def _is_win(x):
    return (x['r'] > 0) if x.get('mode') in ('mss_flip', 'bias_sweep', 'range_h1', 'smc', 'smcf', 'smcg') else x['why'] == 'TP'


def simulate(cands):
    cands = sorted(cands, key=lambda x: (x['entry_ts'], x['symbol']))
    fee = FEE_ENTRY_PCT + FEE_EXIT_PCT
    heap = []; closed_pnl = 0.0; used = 0.0; n_open = 0; open_sd = {}
    trades = []; bl = dict(open_same=0, slot=0, margin=0, terbuka=0)
    for idx, cd in enumerate(cands):
        t0 = cd['entry_ts']
        while heap and heap[0][0] <= t0:
            _, _, pnl, margin, sd = heapq.heappop(heap)
            closed_pnl += pnl; used -= margin; n_open -= 1; open_sd[sd] = open_sd.get(sd, 1) - 1
        sd = (cd['symbol'], cd['d'])
        if ONE_POS_PER_DIR and open_sd.get(sd, 0) > 0:
            bl['open_same'] += 1; continue
        if n_open >= MAX_CONCURRENT:
            bl['slot'] += 1; continue
        bal = INITIAL_BALANCE + closed_pnl
        risk = bal * RISK_PCT
        notional = risk / (cd['dist'] / cd['entry'])
        margin = notional / LEVERAGE
        if used + margin > bal * MARGIN_USAGE_CAP:
            bl['margin'] += 1; continue
        if cd['why'] is None:                      # belum selesai di akhir data: menahan slot/margin, tidak dihitung
            bl['terbuka'] += 1
            heapq.heappush(heap, (float('inf'), idx, 0.0, margin, sd)); used += margin; n_open += 1; open_sd[sd] = open_sd.get(sd, 0) + 1
            continue
        feeR = fee * cd['entry'] / cd['dist']
        gr = cd.get('gross_r')
        r = ((cd['rr'] if cd['why'] == 'TP' else -1.0) if gr is None else gr) - feeR
        pnl = r * risk
        tr = dict(cd); tr['r'] = r; tr['pnl'] = pnl; tr['bal_before'] = bal; tr['fee_r'] = feeR
        trades.append(tr)
        heapq.heappush(heap, (cd['exit_ts'], idx, pnl, margin, sd)); used += margin; n_open += 1; open_sd[sd] = open_sd.get(sd, 0) + 1
    run = INITIAL_BALANCE; pk = INITIAL_BALANCE; mdd = 0.0
    for tr in sorted(trades, key=lambda x: x['exit_ts']):
        run += tr['pnl']; tr['bal_after'] = run
        pk = max(pk, run); mdd = max(mdd, (pk - run) / pk * 100)
    trades.sort(key=lambda x: x['entry_ts'])
    nt = len(trades); nw = sum(1 for x in trades if _is_win(x)); tot_r = sum(x['r'] for x in trades)
    summ = dict(n_trades=nt, n_win=nw, n_loss=nt - nw, wr=(nw / nt * 100 if nt else 0.0), total_r=tot_r,
                avg_r=(tot_r / nt if nt else 0.0), avg_rr=(sum(x['rr'] for x in trades) / nt if nt else 0.0), fee_r=sum(x['fee_r'] for x in trades), gross_r=sum(x['r'] + x['fee_r'] for x in trades),
                avg_dist_pct=(sum(x['dist'] / x['entry'] for x in trades) / nt * 100 if nt else 0.0), final_balance=run, roi=(run / INITIAL_BALANCE - 1) * 100, mdd=mdd)
    return trades, summ, bl


def monthly_breakdown(trades, start=None):
    by = {}
    for tr in sorted(trades, key=lambda x: x['exit_ts']):
        by.setdefault(_wib(tr['exit_ts'])[:7], []).append(tr)
    rows = []; bal = INITIAL_BALANCE if start is None else start
    for mth, L in by.items():
        pr = sum(x['pnl'] for x in L); nw = sum(1 for x in L if _is_win(x))
        rows.append(dict(month=mth, start=bal, end=bal + pr, profit=pr, growth=(pr / bal * 100 if bal else 0.0),
                         n=len(L), wr=nw / len(L) * 100, total_r=sum(x['r'] for x in L)))
        bal += pr
    avg = sum(r['growth'] for r in rows) / len(rows) if rows else 0.0
    return rows, avg


def simulate_separate(cands, symbols=None):
    """Backtest TERPISAH per koin: tiap koin punya akun sendiri (modal INITIAL_BALANCE, risk 1% dari saldo koin itu, margin/slot/posisi searah dihitung per koin). Hasil gabungan = penjumlahan akun-akun terpisah itu."""
    by = {}
    for cd in cands:
        by.setdefault(cd['symbol'], []).append(cd)
    syms = list(symbols) if symbols else []
    for sy in by:
        if sy not in syms:
            syms.append(sy)
    trades = []; bl = dict(open_same=0, slot=0, margin=0, terbuka=0); res = []
    for sy in syms:
        t, sm, b = simulate(by.get(sy, []))
        mo, av = monthly_breakdown(t)
        res.append(dict(symbol=sy, summ=sm, monthly=mo, avg=av, bl=b)); trades.extend(t)
        for k_ in bl:
            bl[k_] += b[k_]
    trades.sort(key=lambda x: (x['entry_ts'], x['symbol']))
    nt = len(trades); nw = sum(1 for x in trades if _is_win(x)); tot_r = sum(x['r'] for x in trades); nc = max(len(syms), 1)
    fin = sum(r_['summ']['final_balance'] for r_ in res); modal = INITIAL_BALANCE * nc
    summ = dict(n_trades=nt, n_win=nw, n_loss=nt - nw, wr=(nw / nt * 100 if nt else 0.0), total_r=tot_r, avg_r=(tot_r / nt if nt else 0.0),
                avg_rr=(sum(x['rr'] for x in trades) / nt if nt else 0.0), fee_r=sum(x['fee_r'] for x in trades), gross_r=sum(x['r'] + x['fee_r'] for x in trades),
                avg_dist_pct=(sum(x['dist'] / x['entry'] for x in trades) / nt * 100 if nt else 0.0), final_balance=fin, roi=(fin / modal - 1) * 100,
                mdd=max([r_['summ']['mdd'] for r_ in res] + [0.0]), modal_total=modal, n_coins=nc)
    return trades, summ, bl, res


def per_symbol_breakdown(trades, coin_res=None):
    if coin_res is not None:
        rows = []
        for r_ in coin_res:
            sm = r_['summ']
            rows.append(dict(symbol=r_['symbol'], n=sm['n_trades'], tp=sm['n_win'], sl=sm['n_loss'], wr=sm['wr'], total_r=sm['total_r'], profit=sm['final_balance'] - INITIAL_BALANCE,
                             roi=sm['roi'], mdd=sm['mdd'], final=sm['final_balance'], fee_r=sm['fee_r'], gross_r=sm['gross_r'], avg_rr=sm['avg_rr']))
        rows.sort(key=lambda r: -r['total_r'])
        return rows
    by = {}
    for tr in trades:
        by.setdefault(tr['symbol'], []).append(tr)
    rows = []
    for sym, L in by.items():
        nw = sum(1 for x in L if _is_win(x))
        rows.append(dict(symbol=sym, n=len(L), tp=nw, sl=len(L) - nw, wr=nw / len(L) * 100,
                         total_r=sum(x['r'] for x in L), profit=sum(x['pnl'] for x in L)))
    rows.sort(key=lambda r: -r['total_r'])
    return rows

# ============================================================
# RUN
# ============================================================
def _run():
    global _phase, _trades, _summary, _funnel, _monthly, _avg_monthly_growth, _per_symbol, _coin_res
    try:
        _log_msg(f"🚀 Backtest {NS_MODE} — {len(SYMBOLS)} koin, {BACKTEST_START_DATE} s/d {BACKTEST_END_DATE}")
        alur = (("H1: candle range + candle inside" if RH_STRATEGY != 'sweep' else "H1: range dari candle sebelum inside -> sweep sisi inside = bias") if NS_MODE == 'range_h1' else None) or ((f"TF {BS_TF}m: struktur P -> MSS = bias -> low tersentuh -> MSS di M5" if BS_ENTRY == 'mss_m5' else f"TF {BS_TF}m: struktur P -> MSS = bias -> sweep + engulfing di range") if NS_MODE == 'bias_sweep' else "M5 saja: struktur P -> swing di-break (MSS) -> flip saat MSS lawan" if NS_MODE == 'mss_flip' else "M5 saja: BOS besar (P ditembus P baru, swing low di-sweep wick, P baru di-break) -> rantai P dari ujung bawah -> swing low P tersentuh" if NS_MODE == 'fibo_bos' else "M5 saja, tanpa level -> cari MSS" if NS_MODE == 'mss_only' else "level = acuan -> tersentuh M5 -> MSS" if NS_MODE == 'touch' else
                "break-out body -> MSS pertama (acuan) -> acuan tersentuh -> MSS kedua")
        if NS_MODE == 'smc_simple':
            alur = "H1: struktur (P ditembus P baru via close) -> swing di-break = MSS = ganti bias -> FVG dari swing sampai tertinggi"
        if NS_MODE == 'fvg_sr':
            alur = 'H4: pullback EMA20' if SR_CONF_MODE == 'pullback' else f'H2: momentum {MO_N // 12} hari' if SR_CONF_MODE == 'momentum' else ('H1: sweep high/low kemarin' if SR_CONF_MODE == 'sweep' else f'H1: breakout {BO_N} candle') if SR_CONF_MODE in ('breakout', 'sweep', 'momentum', 'pullback') else 'H1: FVG + support/resistance di dalam gap'
        _log_msg(f"   Mode {NS_MODE}: {'' if NS_MODE in ('mss_only', 'fibo_bos', 'mss_flip', 'bias_sweep', 'range_h1', 'smc_simple', 'fvg_sr') else f'level awal H1 (tanpa FVG, filter ujung wick {NS_LV_N} kiri-kanan) -> '}{alur} -> {_entry_desc()}. "
                 f"Risk {RISK_PCT*100:.1f}%/trade, leverage {LEVERAGE:g}x, slot {'tanpa batas' if MAX_CONCURRENT == float('inf') else int(MAX_CONCURRENT)}.")
        all_c = []; tot = {}; done_syms = []
        for symbol in SYMBOLS:
            _log_msg(f"📊 {symbol}: fetch M5...")
            df = fetch_bybit_m5(symbol)
            if df is None or df.empty:
                _log_msg(f"   ⚠ {symbol}: data kosong, skip."); continue
            cands, st = process_coin(symbol, df)
            all_c.extend(cands); done_syms.append(symbol)
            for k, v in st.items():
                tot[k] = tot.get(k, 0) + v
            if NS_MODE == 'fvg_sr' and SR_CONF_MODE in ('breakout', 'sweep', 'momentum', 'pullback'):
                _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, entry {len(cands)}.")
            elif NS_MODE == 'fvg_sr':
                _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, FVG {st['sr_fvg']}, setup {st['sr_setup']}, terisi {len(cands)}.")
            elif NS_MODE == 'smc_simple':
                if SMC_ENGINE in ('fvg', 'fvg2'):
                    _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, FVG H1 {st['fe_fvg']}, pemicu M5 {st['fe_trig']} (balikan {st['fe_trig_rev']}), halangan ditandai {st['fe_block']}, MSS M5 {st['smc_m5_mss']} -> {len(cands)} entry.")
                else:
                    _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, struktur H1 {st['smc_struct']}, MSS H1 {st['smc_mss']}, gap FVG tersentuh {st['smc_fvg_arm']} (gugur top {st['smc_cancel_top']}, bias ganti {st['smc_cancel_bias']}), "
                             f"struktur M5 {st['smc_m5_struct']}, MSS M5 {st['smc_m5_mss']} (dilewati {st['smc_invalid']}) -> {len(cands)} entry.")
            elif NS_MODE == 'range_h1':
                _log_msg(_rh_log_line(symbol, df, st, cands))
            elif NS_MODE == 'bias_sweep' and BS_ENTRY == 'mss_m5':
                _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, bias {st['bs_bias']} (balik {st['bs_flipback']}, kosong {st['bs_clear']}), low/high tersentuh {st['m5_touch']}, P baru M5 {st['m5_newp']}, MSS M5 {st['m5_mss']} (batal: top {st['m5_cancel_top']}, ujung bias {st['m5_cancel_end']}, bias berubah {st['m5_cancel_bias']}) -> {len(cands)} trade.")
            elif NS_MODE == 'bias_sweep':
                _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, bias {st['bs_bias']} (balik {st['bs_flipback']}, kosong {st['bs_clear']}), sweep {st['bs_sweep']}, engulfing {st['bs_engulf']}, limit {st['bs_setup']} (batal TP {st['bs_cancel_tp']}, batal bias {st['bs_cancel_bias']}, terisi {st['bs_fill']}) -> {len(cands)} trade.")
            elif NS_MODE == 'mss_flip':
                _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, P valid {st['mf_p']}, struktur {st['mf_struct']}, MSS {st['mf_mss']} (flip {st['mf_flip']}, kena SL {st['mf_sl']}, entry balik setelah SL {st['mf_rev']}, searah diabaikan {st['mf_same']}) -> {len(cands)} entry.")
            else:
              _log_msg(f"   ✅ {symbol}: {len(df):,} candle M5, {st['level']} level ({st['level_valid']} lolos filter), break-out {st['breakout']}, MSS1 {st['mss1']}, "
                       f"tersentuh {st['touch']}, sinyal {st['signal']} (kembar {st['dup']}) -> {len(cands)} kandidat entry.")
        if SEPARATE_COINS:
            _log_msg(f"🧮 Simulasi TERPISAH per koin ({len(all_c)} kandidat, modal ${INITIAL_BALANCE:g} per koin)...")
            trades, summ, bl, coin_res = simulate_separate(all_c, done_syms)
            monthly, avg = monthly_breakdown(trades, start=summ['modal_total'])
            per_sym = per_symbol_breakdown(trades, coin_res)
        else:
            _log_msg(f"🧮 Simulasi gabungan ({len(all_c)} kandidat)...")
            trades, summ, bl = simulate(all_c); coin_res = []
            monthly, avg = monthly_breakdown(trades)
            per_sym = per_symbol_breakdown(trades)
        funnel = dict(tot); funnel.update(bl)
        with _lock:
            _trades[:] = trades; _summary.clear(); _summary.update(summ); _funnel.clear(); _funnel.update(funnel)
            _monthly[:] = monthly; _avg_monthly_growth = avg; _per_symbol[:] = per_sym; _coin_res = coin_res
            _phase = 'done'
        _log_msg(f"✅ SELESAI. {summ['n_trades']} trade, WR {summ['wr']:.1f}%, Total R {summ['total_r']:.2f}, "
                 f"Balance akhir ${summ['final_balance']:.2f} (ROI {summ['roi']:+.1f}%), max DD {summ['mdd']:.1f}%")
    except Exception as e:
        import traceback
        _log_msg(f"❌ ERROR: {e}")
        _log_msg(traceback.format_exc())
        with _lock:
            _phase = 'error'

# ============================================================
# OUTPUT TXT
# ============================================================
def _wibs(ts_ms):
    if ts_ms is None:
        return '-'
    dt = datetime.fromtimestamp(int(ts_ms) / 1000, tz=timezone.utc) + timedelta(hours=7)
    return dt.strftime('%d %b %H:%M')


def _bsm_block(k, tr):
    g = lambda v: f"{v:.8g}"
    long_ = tr['d'] == 'Long'
    held = (tr['exit_idx'] - tr['t']) * 5
    why = {'SL': 'SL kena', 'TP': 'TP kena'}.get(tr['why'], tr['why'])
    lo_hi = ('low', 'high') if long_ else ('high', 'low')
    kind = ('MSS + struktur searah' if BS_CONFIRM > 0 else 'MSS') if tr['bias_kind'] == 'mss' else 'balik setelah ujung MSS ter-break'
    o = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['gross_r']:+.2f}R", f"Fee : -{tr['fee_r']:.2f}R",
         f"Exit oleh : {why}", f"Bias H1 : {tr['d']} ({kind})", *(([f"Ujung struktur terakhir : {g(tr['zone_src']['sw_px'])}, {_wib(tr['zone_src']['sw_ts'])[5:]} (swing {'low' if tr['d'] == 'Long' else 'high'} struktur ke-{tr['zone_src']['ns']} = batas {('bawah' if tr['d'] == 'Long' else 'atas') if tr['zone_src'].get('minis') is not None else ('atas' if tr['d'] == 'Long' else 'bawah')} zona)"]
          + [f"P{tr['zone_src']['ns'] + 1 - (len(tr['zone_src']['plist']) - 1 - q_)} : {g(px_)}, {_wib(ts_)[5:]}" for q_, (ts_, px_) in enumerate(tr['zone_src']['plist'][-BS_TXT_NP:], start=len(tr['zone_src']['plist']) - len(tr['zone_src']['plist'][-BS_TXT_NP:]))]
          + ([f"Syarat struktur ke-{tr['zone_src']['ns']} : P{tr['zone_src']['ns'] + 1} {'harus melewati wick' if tr['zone_src']['thr_kind'] != 'body' else 'menyentuh ujung body'} P{tr['zone_src']['ns']} = {g(tr['zone_src']['thr_px'])}"] if tr['zone_src'].get('thr_px') is not None else [])
          + (([f"Mini-struktur dalam struktur ke-{tr['zone_src']['ns']} (dari ujung swing sampai tertinggi) : {len(tr['zone_src']['minis'])}"]
              + [f"   m{i_ + 1} : P {g(m_['p0_px'])}, {_wib(m_['p0_ts'])[5:]} -> P {g(m_['p1_px'])}, {_wib(m_['p1_ts'])[5:]} | swing {g(m_['sw_px'])}, {_wib(m_['sw_ts'])[5:]}" for i_, m_ in enumerate(tr['zone_src']['minis'])]
              + [f"Swing mini-struktur terakhir (batas {'atas' if tr['d'] == 'Long' else 'bawah'} zona) : {g(tr['zone_src']['mini_px'])}, {_wib(tr['zone_src']['mini_ts'])[5:]}"]) if tr['zone_src'].get('minis') is not None else []))
         if (BS_ZONE and tr.get('zone_src')) else []), *([f"Zona low ({'ujung swing struktur s/d swing mini-struktur terakhir' if (tr.get('zone_src') or {}).get('minis') is not None else 'ujung bawah swing struktur terbaru s/d ujung MSS'}) : {tr['zone_lo']:.8g} - {tr['zone_hi']:.8g}" if tr['d'] == 'Long' else f"Zona high ({'swing mini-struktur terakhir s/d ujung swing struktur' if (tr.get('zone_src') or {}).get('minis') is not None else 'ujung atas swing struktur terbaru s/d ujung MSS'}) : {tr['zone_hi']:.8g} - {tr['zone_lo']:.8g}"] if (BS_ZONE and tr.get('zone_hi') is not None) else []), *([f"Bias live saat MSS M5 : {tr['live_dir']} ({'trade dari bias LIVE' if tr.get('from_live') else 'trade dari bias LAMA ' + tr['d'] + ', bias live sudah ' + str(tr['live_dir'])})"] if tr.get('dual') and tr.get('live_dir') else []), (f"Ujung bias (acuan, tidak mengakhiri bias) : {g(tr['bias_end'])}" if not BS_M5_ENDBREAK else f"Ujung bias (invalidasi) : {g(tr['bias_end'])}"), f"Percobaan ke- (dalam bias yang sama) : {tr.get('try_no', 1)}",
         *([f"Fibonacci H1 : 100% = {g(tr['fib_lo'])} ({'ujung swing struktur' + str(tr.get('fib_n', 0)) + ', ' + _wib(tr['fib_src_ts']) if tr.get('fib_src_ts') else 'ujung bias'}) | 0% = {g(tr['fib_hi'])} (titik {'tertinggi' if long_ else 'terendah'}) | {BS_FIB_DEPTH * 100:g}% = {g(tr['fib_hi'] + BS_FIB_DEPTH * (tr['fib_lo'] - tr['fib_hi']))}", f"Kedalaman low yang disentuh : {tr['fib_depth'] * 100:.0f}% range"] if tr.get('fib_lo') is not None and tr.get('fib_depth') is not None else []),
         *([f"1. Masuk zona (candle M5 pertama) : {_wib(tr['zin_ts'])}" if tr.get('zin_ts') else "1. Zona : tanpa batas (BS_ZONE=0 atau belum ada struktur)",
            f"2. Ujung {'bawah' if long_ else 'atas'} M5 awal (P, {lo_hi[0]} terdalam sejak masuk zona) : {_wib(tr['p0_ts'])} @ {g(tr['cand_px'])}",
            f"3. FVG H1 tersentuh (M5) : {_wib(tr.get('fvg_hit_ts') or tr['touch_ts'])}", *([f"   Close break MSS (M5) : {g(tr['mss_close'])} ({'di atas tepi atas' if long_ else 'di bawah tepi bawah'} gap FVG {g(tr['fvg_edge0'] if tr.get('fvg_edge0') is not None else tr['fvg_edge'])})"] if (tr.get('fvg_edge') is not None and tr.get('mss_close') is not None) else []), f"   MSS dicari sejak : {_wib(tr['touch_ts'])} ({('pertama kali masuk zona' + (', dibaca ulang saat FVG tersentuh' if tr.get('replayed') else '')) if tr.get('start') == 'zona' else 'FVG tersentuh'})", *[f"   MSS keduluan (FVG belum tersentuh) dilewati : swing {g(e_[1])} ({_wib(e_[3])}) ditembus close {g(e_[2])} pada {_wib(e_[0])} -> rantai P dilanjutkan" for e_ in (tr.get('early') or [])], *([(f"   FVG terakhir ({_wib(tr['fvg_last_ts'])}) diabaikan (aturan: FVG terakhir selalu diabaikan), FVG lain dipakai" if tr.get('skip_mode') == 'always' else f"   Struktur terakhir hanya sweep (wick menembus P sebelumnya, tidak ada close): FVG terakhir ({_wib(tr['fvg_last_ts'])}) diabaikan, FVG lain dipakai")] if (tr.get('sweep') and tr.get('fvg_last_ts')) else [])] if tr.get('trig') == 'fvg' else
           [f"1. {lo_hi[0].capitalize()} H1 (candle) : {_wib(tr['cand_ts'])} @ {g(tr['cand_px'])}",
            f"2. Ujung {'bawah' if long_ else 'atas'} M5 awal (P) : {_wib(tr['p0_ts'])}",
            f"3. {lo_hi[0].capitalize()} H1 tersentuh (M5) : {_wib(tr['touch_ts'])}"]),
         *([f"   FVG H1{'' if tr.get('trig') == 'fvg' else ' (' + ('di bawah' if long_ else 'di atas') + ' ' + lo_hi[0] + ')'} : {('sisa gap' if (BS_FVG_GAP and tr.get('fvg_edge0') is not None) else ('zona fresh' if not BS_FVG_GAP else 'zona'))} {g(min(tr['fvg_edge'], tr['fvg_far']))} - {g(max(tr['fvg_edge'], tr['fvg_far']))}" + (f" (gap asli {g(min(tr['fvg_edge0'], tr['fvg_far']))} - {g(max(tr['fvg_edge0'], tr['fvg_far']))}, {'sudah terisi sebagian' if abs(tr['fvg_edge0'] - tr['fvg_edge']) > 1e-12 else 'belum terisi'})" if (BS_FVG_GAP and tr.get('fvg_edge0') is not None) else "") + f" (candle tengah FVG {_wib(tr['fvg_ts'])})", f"   FVG tersentuh (M5), sebelum MSS : {_wib(tr['fvg_hit_ts'])}"] if tr.get('fvg_edge') is not None else []),
         f"4. Swing {lo_hi[1]} awal (P awal s/d sentuh){' - tidak dipakai untuk MSS' if tr.get('strict_sw') else ''} : " + (f"{_wib(tr['sw0_ts'])} @ {g(tr['sw0_px'])}" if tr.get('sw0_ts') else 'belum ada')]
    _n1 = tr.get('n_hist1'); _m = 'MSS-2' if _n1 is not None else 'MSS'
    def _m1_lines():
        return [f"   MSS-1 (close M5 menembus swing {g(tr['sw1_px'])}) : {_wib(tr['mss1_ts'])} (tidak entry, tunggu ujung MSS-1)", f"   Ujung MSS-1 : {_wib(tr['uj_ts'])} @ {g(tr['uj_px'])}",
                f"   Ujung MSS-1 tersentuh : {_wib(tr['touch2_ts'])}", f"   Swing MSS-2 awal ({lo_hi[1]} {'tertinggi' if long_ else 'terendah'} dari break MSS-1 s/d ujung tersentuh) : " + (f"{_wib(tr['sw20_ts'])} @ {g(tr['sw20_px'])}" if tr.get('sw20_ts') else 'belum ada')]
    _done = False
    for i_, (pt, pp, st_, sp) in enumerate(tr['hist'][1:], 1):
        if _n1 is not None and i_ == _n1 and not _done:
            o += _m1_lines(); _done = True
        o.append(f"   Struktur {'bearish' if long_ else 'bullish'} {i_} : P baru {_wib(pt)} @ {g(pp)} -> swing {_wib(st_)} @ {g(sp)}" if st_ else f"   Struktur {'bearish' if long_ else 'bullish'} {i_} : P baru {_wib(pt)} @ {g(pp)} -> swing tidak valid" + (", MSS belum bisa (tidak ada swing di antara P sebelumnya dan P ini)" if tr.get('strict_sw') else ", pakai swing sebelumnya"))
    if _n1 is not None and not _done:
        o += _m1_lines()
    o += [f"5. Swing yang di-break ({_m}) : {_wib(tr['sw_ts'])} @ {g(tr['sw_px'])}" + (f" (swing struktur ke-{tr['n_newp']}: di antara P sebelumnya dan P terakhir)" if tr.get('strict_sw') else ""), f"   P (ujung MSS) : {_wib(tr['p_ts'])} @ {g(tr['p_px'])} (P baru ke-{tr['n_newp']})",
          f"6. {_m} (close M5 menembus swing) : {_wib(tr['mss_ts'])}",
          *([f"Limit dipasang (setelah close MSS) : {_wib(tr['set_ts'])}", f"Limit terisi (candle M5) : {_wib(tr['fill_ts'])}", (f"Entry (limit di tepi {'atas' if long_ else 'bawah'} gap FVG H1) : {g(tr['entry'])}" if tr.get('entry_at') == 'fvg' else f"Entry (limit di swing yang di-break) : {g(tr['entry'])}")] if BS_M5_ENTRY != 'market' else [f"Entry (market, close MSS) : {g(tr['entry'])}"]), f"SL acuan ({tr.get('sl_basis', 'ujung MSS')}) : {_wib(tr['sl_ref_ts'])} @ {g(tr['sl_ref_px'])}", f"SL (acuan{' + ' + format(BS_M5_SLBUF, 'g') + '%' if BS_M5_SLBUF else ''}) : {g(tr['sl'])}", f"TP ({'titik tertinggi' if long_ else 'titik terendah'} range) : {g(tr['tp'])}",
          f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%",
          f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {g(tr['exit_px'])}", f"Lama posisi : {held // 60}j {held % 60}m",
          f"Balance setelah : ${tr['bal_after']:.2f}", ""]
    return o


def _bs_block(k, tr):
    g = lambda v: f"{v:.8g}"
    long_ = tr['d'] == 'Long'
    held = (tr['exit_idx'] - tr['t']) * BS_TF
    why = {'SL': 'SL kena', 'TP': 'TP kena'}.get(tr['why'], tr['why'])
    low_hi = ('low', 'high') if long_ else ('high', 'low')
    kind = ('MSS + struktur searah' if BS_CONFIRM > 0 else 'MSS') if tr['bias_kind'] == 'mss' else 'balik setelah ujung MSS ter-break'
    return [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['gross_r']:+.2f}R", f"Fee : -{tr['fee_r']:.2f}R",
            f"Exit oleh : {why}", f"Bias : {tr['d']} ({kind})", f"Ujung bias (invalidasi) : {g(tr['bias_end'])}",
            f"{low_hi[0].capitalize()} yang di-sweep : {_wib(tr['cand_ts'])} @ {g(tr['cand_px'])}",
            f"Candle sweep : {_wib(tr['sw_ts'])} (low {g(tr['sw_lo'])}, high {g(tr['sw_hi'])})",
            f"Candle engulfing : {_wib(tr['eng_ts'])} (open {g(tr['eng_o'])}, close {g(tr['eng_c'])})",
            f"Limit dipasang (setelah close candle) : {_wib(tr['set_ts'])}", f"Limit terisi (candle) : {_wib(tr['fill_ts'])}",
            f"Entry (50% body engulfing) : {g(tr['entry'])}", f"SL ({'ujung wick candle engulfing' if BS_SL == 'eng' else 'ujung wick candle sweep' if BS_SL == 'wick' else '50% range candle sweep'}) : {g(tr['sl'])}", f"TP ({'titik tertinggi' if long_ else 'titik terendah'} range) : {g(tr['tp'])}",
            f"RR rencana : 1:{tr['rr']:.2f}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%",
            f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {g(tr['exit_px'])}", f"Lama posisi : {held // 60}j {held % 60}m",
            f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _flip_block(k, tr):
    g = lambda v: f"{v:.8g}"
    long_ = tr['d'] == 'Long'
    pk, sk = ('swing low', 'swing high') if long_ else ('swing high', 'swing low')
    why = {'SL': 'SL kena', 'FLIP': 'MSS lawan (flip)'}.get(tr['why'], tr['why'])
    held = (tr['exit_idx'] - tr['t']) * MF_TF
    head = [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil bersih : {tr['r']:+.2f}R", f"Hasil kotor : {tr['gross_r']:+.2f}R", f"Fee : -{tr['fee_r']:.2f}R",
            f"Exit oleh : {why}"]
    if tr.get('kind') == 'rev':
        mid = [f"Entry oleh : break ujung MSS (SL trade sebelumnya, masuk {_wib(tr['from_ts'])})", f"Level ujung MSS yang di-break : {g(tr['brk_level'])}",
               f"Pergerakan {'tertinggi' if not long_ else 'terendah'} sebelum break (SL) : {g(tr['ext_px'])} @ {_wib(tr['ext_ts'])}"]
    else:
        mid = [f"Entry oleh : MSS", f"Jumlah struktur sebelum MSS : {tr['ns']}",
               f"P awal rantai ({pk}) : {_wib(tr['p_first_ts'])}",
               f"P lama ({pk}) : {_wib(tr['p_prev_ts'])}",
               f"P baru = ujung MSS ({pk}) : {_wib(tr['p_ts'])} @ {g(tr['p_px'])}",
               f"Struktur terakhir menyentuh ujung {tr['touch_kind']} P lama : {g(tr['touch_px'])}",
               f"Swing yang di-break ({sk}) : {_wib(tr['sw_ts'])} @ {g(tr['sw_px'])}",
               f"MSS (close menembus swing) : {_wib(tr['mss_ts'])}"]
    return head + mid + [f"Entry market : {g(tr['entry'])}", f"SL : {g(tr['sl'])}", f"Jarak SL : {tr['dist'] / tr['entry'] * 100:.2f}%",
            f"Exit waktu : {_wib(tr['exit_ts'])}", f"Exit harga : {g(tr['exit_px'])}", f"Lama posisi : {held // 60}j {held % 60}m",
            f"Balance setelah : ${tr['bal_after']:.2f}", ""]


def _fibo_block(k, tr):
    fb = tr['fb']; long_ = tr['d'] == 'Long'
    ph, pl = ('swing high', 'swing low') if long_ else ('swing low', 'swing high')
    ud = ('atas', 'bawah') if long_ else ('bawah', 'atas')
    g = lambda v: f"{v:.8g}"
    o = [f"TRADE {k} | {tr['d']} | {tr['why']} {tr['r']:+.2f}R | {tr['symbol']}",
         f"Catatan arah : {tr['d']} -> P = {ph}, swing low/high pemicu = {pl} (waktu WIB)", "",
         "1. P LAMA DAN P BARU",
         f"   P lama ({ph}) : {_wibs(fb['p_old'])} @ {g(fb['p_old_px']) if fb['p_old_px'] is not None else '-'}",
         f"   P baru ({ph}, menembus P lama ke {ud[0]}) : {_wibs(fb['p_new'])} @ {g(fb['p_new_px'])}",
         (f"   P lama di-break BODY : {_wibs(fb['brk_ts'])}, close {g(fb['brk_close'])}" if fb.get('brk_ts') is not None else "   P lama di-break BODY : -"),
         f"   {pl.capitalize()} di antara keduanya (L) : {g(fb['L_sweep'])} ({_wibs(fb['L_sw_ts'])})", "",
         f"2. {pl.upper()} DI-SWEEP (WICK)",
         f"   Candle sweep : {_wibs(fb['sweep_ts'])}",
         f"   Wick menyentuh : {g(fb['sweep_px'])} (L = {g(fb['L_sweep'])})",
         f"   Close candle sweep : {g(fb['sweep_close'])} (tidak menembus L, jadi hanya sweep)", "",
         "3. P BARU DI-BREAK = BOS BESAR TERBENTUK",
         f"   Candle break : {_wibs(fb['bos_ts'])}, close {g(fb['bos_close'])} (menembus P baru {g(fb['p_new_px'])})",
         f"   Ujung bawah BOS besar (100%) : {g(fb['bottom_px'])} ({_wibs(fb['bottom_ts'])})", "",
         "4. RANTAI P BARU DARI UJUNG BAWAH"]
    ch = fb['chain']
    for i_, (ts_, px_) in enumerate(ch, 1):
        o.append(f"   P{i_}' : {_wibs(ts_)} @ {g(px_)}" + ("  <- P terakhir" if i_ == len(ch) else ""))
    o += [f"   {pl.capitalize()} pemicu (di antara 2 P terakhir) : {g(fb['L_trig'])} (terbentuk {_wibs(fb['L_trig_ts'])})", "",
          "5. PEMICU",
          f"   {pl.capitalize()} pemicu tersentuh : {_wibs(fb['trig_ts'])} (harga {g(fb['trig_px'])})", "",
          "6. FIBONACCI",
          f"   Ujung atas 0% : {g(fb['top_px'])} ({_wibs(fb['top_ts'])})",
          f"   Ujung bawah 100% : {g(fb['bottom_px'])} ({_wibs(fb['bottom_ts'])})",
          f"   Range : {g(fb['range'])}",
          f"   Entry limit {FB_ENTRY_DEPTH*100:.1f}% : {g(tr['entry'])}",
          f"   SL 100% : {g(tr['sl'])}",
          (f"   TP (ujung body atas BOS besar) : {g(tr['tp'])} ({_wibs(fb['tp_ts'])})" if fb.get('tp_ts') is not None else
           f"   TP (-{FB_TP_EXT*100:.0f}% di luar 0%) : {g(tr['tp'])}"),
          f"   RR target : 1:{tr['rr']:.2f}", "",
          "7. HASIL",
          f"   Limit terfill : {_wibs(fb['fill_ts'])}",
          f"   Exit : {tr['why']} pada {_wibs(tr['exit_ts'])}",
          f"   Hasil : {tr['r']:+.2f}R",
          f"   Balance setelah : ${tr['bal_after']:.2f}", ""]
    return o


def _struct_txt(only=None):
    if NS_MODE == 'fvg_sr':
        return _sr_struct_txt(only)
    if NS_MODE == 'smc_simple':
        return _smc_struct_txt(only)
    if NS_MODE == 'range_h1':
        return _rh_struct_txt(only)
    """TXT struktur H1 (tanpa trade): urutan struktur (P ditembus P baru), MSS long/short, dan pembalikan arah bias. Satu blok per kejadian, satu field per baris."""
    syms = [only] if only else list(_STRUCT_EV)
    o = [f"STRUKTUR H1 (TF {BS_TF}m) - cara bot menemukan struktur, MSS, dan pembalikan arah. Tanpa trade.", f"Waktu = WIB, candle H1 ditulis jam BUKA-nya. Swing N={BS_N} kiri-kanan. P baru harus menyentuh ujung {'body' if MF_BODY else 'wick'} P sebelumnya (P2 dst).",
         f"Bias berubah hanya kalau ada MSS lalu diikuti minimal {max(BS_CONFIRM, 1)} struktur searah MSS (BS_CONFIRM={BS_CONFIRM}).", ""]
    for sy in syms:
        d = _STRUCT_EV.get(sy)
        if not d:
            continue
        ev = d['ev']; tl = lambda e: 'LOW' if e['sup'] else 'HIGH'
        n_ml = sum(1 for e in ev if e['type'] == 'mss' and e['sup']); n_ms = sum(1 for e in ev if e['type'] == 'mss' and not e['sup'])
        biases = [e for e in ev if e['type'] == 'bias']; n_rev = sum(1 for e in biases if e['prev'] is not None and e['prev'] != e['sup'])
        o += ["=" * 60, f"COIN : {sy}", f"Data H1 : {_wib(d['first'])} s/d {_wib(d['last'])} ({d['n']} candle H1)", f"Total struktur low (menuju mss_long) : {sum(1 for e in ev if e['type'] == 'struktur' and e['sup'])}",
              f"Total struktur high (menuju mss_short) : {sum(1 for e in ev if e['type'] == 'struktur' and not e['sup'])}", f"Total mss_long : {n_ml}", f"Total mss_short : {n_ms}",
              f"Bias dimulai/berubah : {len(biases)} (pembalikan arah: {n_rev})", "", "ALUR BIAS (urut waktu)"]
        for e in biases:
            pv = 'awal' if e['prev'] is None else ('Long' if e['prev'] else 'Short')
            o.append(f"   {_wib(e['t'])} | {pv} -> {'Long' if e['sup'] else 'Short'}" + (" (PEMBALIKAN)" if e['prev'] is not None and e['prev'] != e['sup'] else ""))
        o += ["", "KEJADIAN (urut waktu)", ""]
        for i_, e in enumerate(ev, 1):
            ty = e['type']
            if ty == 'struktur':
                o += [f"#{i_} STRUKTUR{e['n']} ({tl(e)}, menuju {'mss_long' if e['sup'] else 'mss_short'})", f"Terkonfirmasi (candle H1) : {_wib(e['t'])}",
                      f"P yang ditembus (P{e['n']}) : {_wib(e['p_old'][0])} @ {e['p_old'][1]:.8g}", f"P penembus (P{e['n'] + 1}) : {_wib(e['p_new'][0])} @ {e['p_new'][1]:.8g}",
                      f"Syarat tembus (ujung {e['basis']} P{e['n']}) : {e['thr']:.8g}", f"Swing yang harus di-break untuk MSS : {_wib(e['sw'][0])} @ {e['sw'][1]:.8g}"]
                if e['pm'] is not None and e['pm'] == (not e['sup']):
                    o.append(f"Catatan : struktur searah mss_{'long' if e['pm'] else 'short'} yang sedang menunggu konfirmasi bias")
                o.append("")
            elif ty == 'mss':
                ln = 'long' if e['sup'] else 'short'; bb = 'belum ada' if e['bias'] is None else ('Long' if e['bias'] else 'Short')
                act = {'searah': f"MSS searah bias ({bb}): bias tetap, ujung bias dipindah ke ujung MSS terbaru", 'pm_tunggu': f"MSS lawan bias ({bb}): bias BELUM berubah, menunggu {e['need']} struktur searah mss_{ln}",
                       'pm_tunggu_ganti': f"MSS lawan bias ({bb}): menggantikan MSS lain yang menunggu, menunggu {e['need']} struktur searah mss_{ln}", 'pm_diabaikan': f"MSS searah MSS yang sedang menunggu: diabaikan", 'bias_langsung': f"bias langsung berubah menjadi {ln.capitalize()}"}[e['action']]
                o += [f"#{i_} MSS_{ln.upper()}", f"Terjadi (candle H1 yang close-nya menembus) : {_wib(e['t'])} close {e['close']:.8g}", f"Swing yang di-break : {_wib(e['sw'][0])} @ {e['sw'][1]:.8g}", f"Jumlah struktur sebelum MSS : {e['n']}",
                      f"P terakhir ({'ujung bawah' if e['sup'] else 'ujung atas'}) : {_wib(e['p_last'][0])} @ {e['p_last'][1]:.8g}", f"Ujung MSS : {e['end']:.8g}", f"Titik {'tertinggi' if e['sup'] else 'terendah'} dari P terakhir sampai MSS : {_wib(e['top'][0])} @ {e['top'][1]:.8g}",
                      f"Bias sebelum : {bb}", f"Aksi bot : {act}", ""]
            elif ty == 'pm_ok':
                o += [f"#{i_} KONFIRMASI STRUKTUR SEARAH mss_{'long' if e['sup'] else 'short'}", f"Waktu : {_wib(e['t'])}", f"Jumlah struktur searah : {e['n']}", ""]
            elif ty == 'bias':
                pv = 'awal (belum ada)' if e['prev'] is None else ('Long' if e['prev'] else 'Short')
                o += [f"#{i_} BIAS {'LONG' if e['sup'] else 'SHORT'}" + (" - PEMBALIKAN ARAH" if e['prev'] is not None and e['prev'] != e['sup'] else ""), f"Waktu : {_wib(e['t'])}", f"Bias sebelum : {pv}", f"Ujung bias : {e['end']:.8g}",
                      f"Titik {'tertinggi' if e['sup'] else 'terendah'} range : {_wib(e['ext_ts'])} @ {e['ext']:.8g}", ""]
            elif ty == 'pm_fail':
                o += [f"#{i_} MSS_{'LONG' if e['sup'] else 'SHORT'} GAGAL", f"Waktu : {_wib(e['t'])}", f"Alasan : ujung MSS ({e['end']:.8g}) ter-break sebelum ada struktur searah; bias tidak berubah", ""]
            elif ty == 'pm_cancel':
                o += [f"#{i_} MSS menunggu DIBATALKAN (muncul MSS searah bias)", f"Waktu : {_wib(e['t'])}", ""]
    return '\n'.join(o).encode('utf-8')


def _trades_txt():
    with _lock:
        trades = list(_trades); phase = _phase
    if not trades:
        return ('Belum ada trade (backtest masih berjalan atau tidak ada sinyal).\n' if phase != 'done' else 'Tidak ada trade.\n').encode('utf-8')
    out = []
    for k, tr in enumerate(trades, 1):
        if tr.get('mode') == 'fvg_sr':
            out += _sr_block(k, tr); continue
        if tr.get('mode') == 'smc':
            out += _smc_block(k, tr); continue
        if tr.get('mode') == 'smcf':
            out += _smcf_block(k, tr); continue
        if tr.get('mode') == 'smcg':
            out += _smcg_block(k, tr); continue
        if tr.get('mode') == 'range_h1':
            out += (_rhb_block(k, tr) if tr.get('rh_kind') == 'break' else _rh_block(k, tr)); continue
        if tr.get('mode') == 'bias_sweep':
            out += (_bsm_block(k, tr) if tr.get('bs_m5') else _bs_block(k, tr)); continue
        if tr.get('mode') == 'mss_flip':
            out += _flip_block(k, tr); continue
        if tr.get('mode') == 'fibo_bos':
            out += _fibo_block(k, tr); continue
        if tr.get('mode') == 'mss_only':
            mid = ([f"P pertama (P1) : {_wib(tr['p1'])}", f"Awal struktur (P-1) : {_wib(tr['pstart'])}"] if tr.get('pstart') is not None else []) + \
                  [f"P MSS (ujung MSS) : {_wib(tr['ptime'])}", f"MSS{'' if tr.get('bos_conf') else ' (entry)'} : {_wib(tr['mss'])}"] + \
                  ([f"SH2 (menembus SH1) : {_wib(tr['sh2'])}", f"SH3 (menembus SH2) : {_wib(tr['sh3'])}", f"Swing BOS (SL) : {_wib(tr['sl_swing'])}",
                    f"BOS terkonfirmasi (entry) : {_wib(tr['bos_conf'])}"] if tr.get('bos_conf') else [])
        elif tr['bo'] is None:
            mid = [f"Level (acuan) : {tr['acuan']:.8g}", f"Level terbentuk : {_wib(tr['formed'])}", f"Level tersentuh M5 : {_wib(tr['touch'])}",
                   f"P MSS (ujung MSS) : {_wib(tr['ptime'])}", f"MSS (entry) : {_wib(tr['mss'])}"]
        else:
            mid = [f"Level : {tr['lvl']:.8g}", f"Level terbentuk : {_wib(tr['formed'])}", f"Break-out H1 : {_wib(tr['bo'])}",
                   f"MSS pertama : {_wib(tr['mss1'])}", f"Acuan : {tr['acuan']:.8g}", f"Acuan tersentuh : {_wib(tr['touch'])}",
                   f"P MSS kedua : {_wib(tr['ptime'])}", f"MSS kedua (entry) : {_wib(tr['mss'])}"]
        if tr.get('bo_m5') is not None:
            mid = [x.replace(' (entry)', '') for x in mid] + [f"Break-out ujung MSS : {_wib(tr['bo_m5'])}", f"Break-in ujung MSS (entry) : {_wib(tr['bi_m5'])}"]
        out += [f"Trade : {k}", f"Coin : {tr['symbol']}", f"Dir : {tr['d']}", f"Hasil : {tr['why']} {tr['r']:+.2f}R"] + mid + [
                f"Entry : {tr['entry']:.8g}", f"SL : {tr['sl']:.8g}", f"TP : {tr['tp']:.8g}", f"RR target : 1:{tr['rr']:.2f}",
                f"Exit waktu : {_wib(tr['exit_ts'])}", f"Balance setelah : ${tr['bal_after']:.2f}", ""]
    return '\n'.join(out).encode('utf-8')


def _funnel_lines(f):
    if NS_MODE == 'fvg_sr':
        return _sr_funnel(f)
    if NS_MODE == 'smc_simple':
        return _smc_funnel(f)
    if NS_MODE == 'range_h1':
        if RH_STRATEGY != 'sweep':
            return _rhb_funnel(f)
        return [f"Candle H1 dibaca : {f.get('h1',0)}", f"Range terbentuk (inside candle) : {f.get('rh_range',0)}", f"Pengamatan berakhir: wick melewati ujung range M : {f.get('rh_exit',0)}",
                f"Candle break (close di luar inside, mematikan sisi itu) : {f.get('rh_brk',0)}", f"Candle wick dua sisi, dua sisi masih tersedia (diabaikan) : {f.get('rh_double',0)}",
                f"Range kadaluarsa (batas tunggu) : {f.get('rh_expired',0)}", f"Setup sweep (arah jelas) : {f.get('rh_setups',0)}", f"Range yang menghasilkan dua arah : {f.get('rh_both',0)}",
                f"SL dibatasi di ujung range : {f.get('rh_capped',0)}", f"Limit batal (ujung range lawan tersentuh dulu / kadaluarsa) : {f.get('rh_cancel',0)}", f"Limit belum terisi di akhir data : {f.get('rh_nofill',0)}",
                f"Posisi terbuka di akhir data : {f.get('rh_open',0)}"]
    if NS_MODE == 'bias_sweep' and BS_ENTRY == 'mss_m5':
        return [f"P valid H1 : {f.get('bs_p',0)}", f"Struktur H1 : {f.get('bs_struct',0)}", f"MSS H1 (semua) : {f.get('bs_mss',0)}", f"Bias berubah/ditetapkan : {f.get('bs_bias',0)}",
                f"Bias balik karena ujung MSS ter-break : {f.get('bs_flipback',0)}", f"Bias dikosongkan : {f.get('bs_clear',0)}", f"Pencarian direset (harga menyentuh titik tertinggi/terendah range) : {f.get('bs_top_reset',0)}",
                f"Low/high H1 tersentuh di M5 : {f.get('m5_touch',0)}", f"P baru M5 (P bawah ditembus, swing dihitung ulang) : {f.get('m5_newp',0)}", f"Sentuhan tanpa swing awal valid : {f.get('m5_noswing',0)}",
                f"Batal: harga sampai titik tertinggi/terendah range : {f.get('m5_cancel_top',0)}", f"Batal: ujung bias tersentuh : {f.get('m5_cancel_end',0)}", f"Low tersentuh saat posisi/limit masih ada (dilewati, cari low lebih bawah) : {f.get('m5_touch_busy',0)}", f"Batal: bias berubah : {f.get('m5_cancel_bias',0)}",
                f"Low dibuang: tidak ada FVG fresh {'di bawah' if True else ''} low (bukan kandidat) : {f.get('fvg_skip_cand',0)}", f"FVG dalam zona: MSS dicari sejak pertama kali masuk zona : {f.get('fvgz_first',0)} | FVG tersentuh : {f.get('fvgz_touch',0)} (MSS keduluan sebelum FVG = tidak valid : {f.get('fvg_mss_first',0)}; break MSS tidak di luar gap FVG = tidak valid : {f.get('mss_in_fvg',0)}) | gagal (MSS kena SL, tunggu FVG lain) : {f.get('fvgz_sl',0)} | dilewati (posisi/limit masih ada) : {f.get('fvgz_busy',0)}", f"Low dibuang: di luar zona struktur terbaru : {f.get('zone_skip_cand',0)} (kandidat lama dibuang karena zona berubah : {f.get('zone_drop',0)})", f"FVG tersentuh setelah low tersentuh : {f.get('fvg_touch',0)}", f"Gugur: MSS M5 terjadi sebelum FVG tersentuh : {f.get('fvg_mss_first',0)}", f"Batal: MSS lawan terjadi lebih dulu (tracker M5) : {f.get('m5_cancel_pm',0)}", f"Low tersentuh saat MSS lawan menunggu konfirmasi (dilewati) : {f.get('pm_block',0)}", f"Low tersentuh saat warm-up ({BS_WARMUP} candle H1 pertama, tidak trade) : {f.get('warm_skip',0)}", f"Low tersentuh tapi di atas {BS_FIB_DEPTH * 100:g}% range Fibonacci (dilewati) : {f.get('fib_skip_touch',0)}", f"MSS-1 M5 terbentuk (tunggu ujung MSS-1) : {f.get('m5_mss1',0)}", f"Ujung MSS-1 tersentuh (cari MSS-2) : {f.get('m5_wait_touch',0)}", f"MSS M5 final terbentuk : {f.get('m5_mss',0)}", f"Limit dipasang : {f.get('bs_setup',0)}", f"Limit batal (TP tersentuh dulu) : {f.get('bs_cancel_tp',0)}", f"Limit belum terisi di akhir data : {f.get('bs_pend_end',0)}", f"MSS dibuang: RR rencana di bawah 1:{BS_M5_MINRR:g} (tidak trade) : {f.get('m5_rr_skip',0)}", f"MSS dibuang (TP/SL tidak valid atau posisi masih terbuka) : {f.get('m5_mss_skip',0)}", f"Entry market (jadi posisi) : {f.get('bs_fill',0)}"]
    if NS_MODE == 'bias_sweep':
        return [f"P valid : {f.get('bs_p',0)}", f"Struktur : {f.get('bs_struct',0)}", f"MSS (semua) : {f.get('bs_mss',0)}", f"MSS menunggu struktur searah (bias belum berubah) : {f.get('bs_pm',0)}", f"  jadi bias setelah ada struktur searah : {f.get('bs_pm_ok',0)}", f"  gagal, ujung MSS ter-break sebelum ada struktur : {f.get('bs_pm_fail',0)}", f"  dibatalkan MSS searah bias : {f.get('bs_pm_cancel',0)}", f"Bias berubah/ditetapkan : {f.get('bs_bias',0)}", f"MSS searah bias (bias tetap, hanya ujung bias dipindah) : {f.get('bs_refresh',0)}",
                f"Bias balik karena ujung MSS ter-break : {f.get('bs_flipback',0)}", f"Bias dikosongkan (ujung bias balik ter-break) : {f.get('bs_clear',0)}",
                f"Pencarian direset (harga menyentuh titik tertinggi/terendah range) : {f.get('bs_top_reset',0)}", f"Low/high gagal (close/body menembus = terbreak, bukan sweep) : {f.get('bs_cand_fail',0)}", f"Candle pertama menyentuh low/high, tidak terbreak (sweep wick) : {f.get('bs_sweep',0)}", f"Low gagal (candle sesudah sentuhan tidak engulfing) : {f.get('bs_eng_fail',0)}", f"  di antaranya close sudah menembus tapi wick engulfing melebihi wick candle sweep : {f.get('bs_eng_wick',0)}", f"Sweep + engulfing : {f.get('bs_engulf',0)}", f"Limit dipasang : {f.get('bs_setup',0)}",
                f"Limit batal (TP tersentuh dulu) : {f.get('bs_cancel_tp',0)}", f"Limit batal (bias berubah) : {f.get('bs_cancel_bias',0)}", f"Limit belum terisi di akhir data : {f.get('bs_pend_end',0)}", f"Limit terisi (jadi posisi) : {f.get('bs_fill',0)}"]
    if NS_MODE == 'mss_flip':
        return [f"P valid (swing {MF_N} kiri-kanan) : {f.get('mf_p',0)}", f"Struktur (P baru menembus P lama) : {f.get('mf_struct',0)}", f"MSS terbentuk : {f.get('mf_mss',0)}",
                f"Entry (MSS jadi posisi) : {f.get('signal',0)}", f"Posisi ditutup flip (MSS lawan) : {f.get('mf_flip',0)}", f"Posisi kena SL : {f.get('mf_sl',0)}",
                f"MSS searah saat posisi terbuka (diabaikan) : {f.get('mf_same',0)}", f"Entry lawan arah setelah SL (break ujung MSS) : {f.get('mf_rev',0)}", f"MSS dibuang (jarak SL nol) : {f.get('mf_nodist',0)}"]
    if NS_MODE == 'fibo_bos':
        return [f"P lama cuma dilewati wick, tidak di-break body (dibuang) : {f.get('fb_wickonly',0)}", f"Pasangan P (P di-break body P baru, swing low valid) : {f.get('fb_pair',0)}", f"Pasangan tanpa swing low valid : {f.get('fb_pair_noL',0)}",
                f"Swing low di-sweep wick : {f.get('fb_sweep',0)}", f"Swing low di-break body (batal) : {f.get('fb_closebreak',0)}", f"P di-break tanpa sweep (batal) : {f.get('fb_nosweep',0)}",
                f"BOS besar terbentuk : {f.get('fb_bos',0)}", f"BOS besar batal (ujung bawah diambil sebelum pemicu) : {f.get('fb_invalid',0)}",
                f"Swing low P tersentuh (pemicu) : {f.get('fb_trigger',0)}", f"Limit batal (TP tercapai sebelum terfill) : {f.get('fb_cancel',0)}",
                f"Limit tidak terfill sampai akhir data : {f.get('fb_nofill',0)}", f"Limit terfill (sinyal entry) : {f.get('signal',0)}"]
    if NS_MODE == 'mss_only':
        if NS_BOS:
            return [f"MSS tanpa BOS sampai akhir jendela : {f.get('no_bos',0)}", f"MSS gagal (ujung MSS tertembus sebelum BOS) : {f.get('bos_gagal',0)}",
                    f"Sinyal entry (BOS terbentuk) : {f.get('signal',0)}"]
        return [f"Sinyal MSS (entry langsung) : {f.get('signal',0)}"]
    base = [f"Level H1 awal (pola c1/c2) : {f.get('level',0)}", f"Level lolos filter {NS_LV_N} kiri-kanan : {f.get('level_valid',0)}"]
    if NS_MODE == 'touch':
        return base + [f"Level tersentuh M5 : {f.get('touch',0)}", f"Level tak pernah tersentuh : {f.get('no_touch',0)}",
                       f"Tanpa MSS setelah tersentuh : {f.get('no_mss2',0)}", f"Sinyal entry (MSS) : {f.get('signal',0)}"]
    return base + [f"Break-out : {f.get('breakout',0)}", f"Tanpa MSS pertama : {f.get('no_mss1',0)}",
                   f"MSS pertama (acuan) : {f.get('mss1',0)}", f"Acuan tak pernah tersentuh : {f.get('no_touch',0)}",
                   f"Acuan tersentuh : {f.get('touch',0)}", f"Tanpa MSS kedua : {f.get('no_mss2',0)}", f"Sinyal entry (MSS kedua) : {f.get('signal',0)}"]


def _ringkasan_txt():
    with _lock:
        s = dict(_summary); f = dict(_funnel); mo = list(_monthly); avg = _avg_monthly_growth; ps = list(_per_symbol); phase = _phase; cres = list(_coin_res); trs = list(_trades)
    if phase != 'done':
        return f'Backtest belum selesai (status: {phase}).\n'.encode('utf-8')
    o = [f"RINGKASAN BACKTEST {NS_MODE}", f"Periode : {BACKTEST_START_DATE} s/d {BACKTEST_END_DATE}", f"Koin : {len(SYMBOLS)}", *([f"Mode akun : TERPISAH per koin, modal ${INITIAL_BALANCE:g} masing-masing (total modal ${s.get('modal_total', 0):.0f}); angka di bawah = penjumlahan semua koin, Max drawdown = terburuk di antara koin"] if SEPARATE_COINS else []),
         f"Total trade : {s['n_trades']}", f"Menang / Kalah : {s['n_win']} / {s['n_loss']}", f"Win rate : {s['wr']:.1f}%",
         f"Total R : {s['total_r']:.2f}", f"Rata-rata R : {s['avg_r']:.2f}", (f"Total R kotor (sebelum fee) : {s.get('gross_r',0):.2f}" if NS_MODE in ('mss_flip', 'bias_sweep', 'range_h1', 'smc_simple', 'fvg_sr') else f"Rata-rata RR target : 1:{s.get('avg_rr',0):.2f}"), (f"Total fee : -{s.get('fee_r',0):.2f}R" if NS_MODE in ('mss_flip', 'bias_sweep', 'range_h1', 'smc_simple', 'fvg_sr') else ""), (f"Rata-rata jarak SL : {s.get('avg_dist_pct',0):.2f}% dari entry" if NS_MODE in ('mss_flip', 'bias_sweep', 'range_h1', 'smc_simple', 'fvg_sr') else ""), f"Balance awal : ${s.get('modal_total', INITIAL_BALANCE) if SEPARATE_COINS else INITIAL_BALANCE:.2f}" + (" (total semua koin)" if SEPARATE_COINS else ""),
         f"Balance akhir : ${s['final_balance']:.2f}", f"ROI : {s['roi']:+.1f}%", f"Max drawdown : {s['mdd']:.1f}%",
         f"Rata-rata growth per bulan : {avg:+.2f}%", "", "FUNNEL",
         ] + _funnel_lines(f) + _rh_exit_lines(trs) + [
         ] + ([] if NS_MODE in ('fibo_bos', 'mss_flip', 'bias_sweep', 'range_h1', 'smc_simple', 'fvg_sr') else [f"Dibuang: TP tidak valid (di sisi salah dari entry) : {f.get('tp_invalid',0)}"] if NS_MODE == 'mss_only' else [f"Ujung MSS tak pernah break-out : {f.get('no_bo',0)}", f"Kadaluarsa (tak break-in dlm {NS_EXPIRE_MIN} menit) : {f.get('expired',0)}", f"Dibuang: entry sudah lewat titik TP terjauh : {f.get('tp_invalid',0)}"]) + [
         f"Sinyal kembar dilewati : {f.get('dup',0)}", f"Dilewati posisi searah masih terbuka : {f.get('open_same',0)}",
         f"Dilewati batas slot : {f.get('slot',0)}", f"Dilewati margin kurang : {f.get('margin',0)}",
         f"Posisi belum selesai di akhir data : {f.get('terbuka',0)}", "", "PER BULAN (basis waktu exit, WIB" + ("; gabungan semua koin, balance = total semua akun)" if SEPARATE_COINS else ")")]
    for m in mo:
        o += [f"Bulan : {m['month']}", f"Trade : {m['n']}", f"Win rate : {m['wr']:.1f}%", f"Total R : {m['total_r']:.2f}",
              f"Balance awal : ${m['start']:.2f}", f"Balance akhir : ${m['end']:.2f}", f"Growth : {m['growth']:+.2f}%", ""]
    if SEPARATE_COINS and cres:
        o += [f"BACKTEST TERPISAH PER KOIN (urut total R, modal ${INITIAL_BALANCE:g} masing-masing)", ""]
        cm = {r_['symbol']: r_ for r_ in cres}
        for r in ps:
            c_ = cm[r['symbol']]; sm = c_['summ']
            o += [f"Coin : {r['symbol']}", f"Modal awal : ${INITIAL_BALANCE:g}", f"Trade : {sm['n_trades']}", f"Menang / Kalah : {sm['n_win']} / {sm['n_loss']}", f"Win rate : {sm['wr']:.1f}%",
                  f"Total R : {sm['total_r']:.2f}", f"Total R kotor (sebelum fee) : {sm['gross_r']:.2f}", f"Total fee : -{sm['fee_r']:.2f}R", (f"Rata-rata RR rencana : 1:{sm['avg_rr']:.2f}" if not RH_NOTP else f"Exit : tanpa TP awal ({RH_EXIT_MODE})"),
                  f"Balance akhir : ${sm['final_balance']:.2f}", f"ROI : {sm['roi']:+.1f}%", f"Max drawdown : {sm['mdd']:.1f}%", f"Rata-rata growth per bulan : {c_['avg']:+.2f}%",
                  f"Dilewati batas slot / margin / searah : {c_['bl']['slot']} / {c_['bl']['margin']} / {c_['bl']['open_same']}"]
            for m in c_['monthly']:
                o += [f"   Bulan {m['month']} : {m['n']} trade, WR {m['wr']:.0f}%, R {m['total_r']:+.2f}, balance ${m['start']:.2f} -> ${m['end']:.2f} ({m['growth']:+.2f}%)"]
            o += [""]
        return '\n'.join(o).encode('utf-8')
    o += ["PER KOIN (urut total R)"]
    for r in ps:
        o += [f"Coin : {r['symbol']}", f"Trade : {r['n']}", f"Menang / Kalah : {r['tp']} / {r['sl']}", f"Win rate : {r['wr']:.1f}%",
              f"Total R : {r['total_r']:.2f}", f"Profit : ${r['profit']:.2f}", ""]
    return '\n'.join(o).encode('utf-8')

# ============================================================
# DASHBOARD
# ============================================================
def _render_html():
    with _lock:
        phase = _phase; s = dict(_summary); f = dict(_funnel); mo = list(_monthly); avg = _avg_monthly_growth
        ps = list(_per_symbol); log_cp = list(_log[-200:])
    refresh = '<meta http-equiv="refresh" content="8">' if phase == 'running' else ''
    st_txt = {'running': '⏳ Berjalan...', 'done': '✅ Selesai', 'error': '❌ Error (lihat log)'}.get(phase, phase)
    body = [f"<h2>Backtest {NS_MODE}</h2><p>{st_txt} — {len(SYMBOLS)} koin, {BACKTEST_START_DATE} s/d {BACKTEST_END_DATE}</p>"
            + ((f"<div class='note'>Mode <b>fvg_sr</b>: " if NS_MODE == 'fvg_sr' else None) or (_rh_note() if NS_MODE == 'range_h1' else (_smc_note() if NS_MODE == 'smc_simple' else None)) or ((f"<div class='note'>Mode <b>bias_sweep</b> (TF {BS_TF}m): struktur P → <b>MSS</b> = bias → low tersentuh → <b>MSS di M5</b> → " if BS_ENTRY == 'mss_m5' else f"<div class='note'>Mode <b>bias_sweep</b> (TF {BS_TF}m): struktur P → <b>MSS</b> = bias → sweep + engulfing di range → limit 50% body → ") if NS_MODE == 'bias_sweep' else "<div class='note'>Mode <b>mss_flip</b> (M5 saja): struktur P → <b>MSS</b> → " if NS_MODE == 'mss_flip' else
               "<div class='note'>Mode <b>mss_only</b>: murni M5, tanpa level H1 → cari <b>MSS</b> → " if NS_MODE == 'mss_only' else
               "<div class='note'>Mode <b>fibo_bos</b> (M5 saja): " if NS_MODE == 'fibo_bos' else
               f"<div class='note'>Level awal H1 (tanpa FVG, ujung wick {NS_LV_N} kiri-kanan) = <b>acuan</b> → tersentuh di M5 → cari <b>MSS</b> → "
               if NS_MODE == 'touch' else
               f"<div class='note'>Level awal H1 (tanpa FVG, ujung wick {NS_LV_N} kiri-kanan) → break-out body → <b>MSS pertama</b> (acuan) → acuan tersentuh → <b>MSS kedua</b> → "))
            + f"{_entry_desc()}. Risk {RISK_PCT*100:.1f}%/trade (compounding), leverage {LEVERAGE:g}x. {'Backtest TERPISAH per koin, modal masing-masing.' if SEPARATE_COINS else 'Akun gabungan.'}</div>"]
    if phase == 'done' and s:
        cls = 'pos' if s['total_r'] >= 0 else 'neg'
        body.append(f"<div class='cards'><div class='c'><span>Trade</span><b>{s['n_trades']}</b></div>"
                    f"<div class='c'><span>Win rate</span><b>{s['wr']:.1f}%</b></div>"
                    f"<div class='c'><span>Total R</span><b class='{cls}'>{s['total_r']:+.2f}</b></div>"
                    f"<div class='c'><span>ROI</span><b class='{cls}'>{s['roi']:+.1f}%</b></div>"
                    f"<div class='c'><span>Balance</span><b>${s['final_balance']:.2f}</b></div>"
                    f"<div class='c'><span>Max DD</span><b>{s['mdd']:.1f}%</b></div></div>")
        body.append(f"<p><a href='/trades.txt' download='trades_{NS_MODE}.txt'>⬇️ Download trades.txt</a> &nbsp; <a href='/ringkasan.txt' download='ringkasan_{NS_MODE}.txt'>⬇️ Download ringkasan.txt</a> &nbsp; <a href='/struktur.txt' download='struktur_h1_{NS_MODE}.txt'>⬇️ Download struktur H1</a></p><p class='small'><a href='/trades.txt?view=1'>👁 lihat trades</a> &nbsp; <a href='/ringkasan.txt?view=1'>👁 lihat ringkasan</a> &nbsp; <a href='/struktur.txt?view=1'>👁 lihat struktur H1</a> &nbsp; <a href='/logs'>📜 logs</a></p>")
        if NS_MODE == 'fvg_sr' and SR_CONF_MODE in ('breakout', 'sweep', 'momentum', 'pullback'):
            chain = f"sinyal {f.get('bo_sinyal',0)} → entry {f.get('signal',0)}"
        elif NS_MODE == 'fvg_sr':
            chain = f"FVG {f.get('sr_fvg',0)} → ada level {f.get('sr_setup',0)} → terisi {f.get('signal',0)}"
        elif NS_MODE == 'smc_simple':
            chain = (f"Struktur H1 {f.get('smc_struct',0)} → MSS H1 {f.get('smc_mss',0)} → gap FVG tersentuh {f.get('smc_fvg_arm',0)} (gugur top {f.get('smc_cancel_top',0)}, bias ganti {f.get('smc_cancel_bias',0)}) → "
                     f"struktur M5 {f.get('smc_m5_struct',0)} → MSS M5 {f.get('smc_m5_mss',0)} → entry {f.get('signal',0)}")
        elif NS_MODE == 'range_h1':
            chain = _rh_chain(f)
        elif NS_MODE == 'bias_sweep' and BS_ENTRY == 'mss_m5':
            chain = f"MSS H1 {f.get('bs_mss',0)} → bias {f.get('bs_bias',0)} (balik {f.get('bs_flipback',0)}) → low tersentuh {f.get('m5_touch',0)} → MSS M5 {f.get('m5_mss',0)} → entry {f.get('bs_fill',0)} (batal: top {f.get('m5_cancel_top',0)}, ujung bias {f.get('m5_cancel_end',0)}, bias berubah {f.get('m5_cancel_bias',0)})"
        elif NS_MODE == 'bias_sweep':
            chain = f"MSS {f.get('bs_mss',0)} → bias {f.get('bs_bias',0)} (balik {f.get('bs_flipback',0)}) → sweep {f.get('bs_sweep',0)} → engulfing {f.get('bs_engulf',0)} → limit {f.get('bs_setup',0)} (batal TP {f.get('bs_cancel_tp',0)}) → terisi {f.get('bs_fill',0)}"
        elif NS_MODE == 'mss_flip':
            chain = f"P valid {f.get('mf_p',0)} → struktur {f.get('mf_struct',0)} → MSS {f.get('mf_mss',0)} → entry {f.get('signal',0)} (flip {f.get('mf_flip',0)}, SL {f.get('mf_sl',0)}, searah diabaikan {f.get('mf_same',0)})"
        elif NS_MODE == 'fibo_bos':
            chain = f"BOS besar {f.get('fb_bos',0)} → batal {f.get('fb_invalid',0)}, pemicu {f.get('fb_trigger',0)} → limit batal {f.get('fb_cancel',0)}, tidak fill {f.get('fb_nofill',0)} → terfill {f.get('signal',0)}"
        elif NS_MODE == 'mss_only':
            chain = (f"MSS tanpa BOS {f.get('no_bos',0)}, gagal {f.get('bos_gagal',0)} → sinyal BOS {f.get('signal',0)}" if NS_BOS else f"Sinyal MSS M5 {f.get('signal',0)}")
        elif NS_MODE == 'touch':
            chain = f"Level {f.get('level',0)} → lolos filter {f.get('level_valid',0)} → tersentuh M5 {f.get('touch',0)} → sinyal MSS {f.get('signal',0)}"
        else:
            chain = (f"Level {f.get('level',0)} → lolos filter {f.get('level_valid',0)} → break-out {f.get('breakout',0)} → MSS pertama {f.get('mss1',0)} → "
                     f"acuan tersentuh {f.get('touch',0)} → sinyal MSS kedua {f.get('signal',0)}")
        body.append("<h3>Funnel</h3><p class='small'>" + chain +
                    f" [no break-out {f.get('no_bo',0)}, kadaluarsa {f.get('expired',0)}, TP tak valid {f.get('tp_invalid',0)}] (kembar {f.get('dup',0)}, posisi searah terbuka {f.get('open_same',0)}, slot {f.get('slot',0)}, margin {f.get('margin',0)}).</p>")
        body.append(f"<h3>Pertumbuhan per Bulan <small>(rata-rata {avg:+.2f}%/bulan)</small></h3><table><tr><th>Bulan</th><th>Trade</th><th>WR</th><th>R</th><th>Awal</th><th>Akhir</th><th>Growth</th></tr>")
        for m in mo:
            c_ = 'pos' if m['profit'] >= 0 else 'neg'
            body.append(f"<tr><td>{m['month']}</td><td>{m['n']}</td><td>{m['wr']:.0f}%</td><td class='{c_}'>{m['total_r']:+.2f}</td><td>${m['start']:.2f}</td><td>${m['end']:.2f}</td><td class='{c_}'>{m['growth']:+.2f}%</td></tr>")
        body.append("</table>")
        if SEPARATE_COINS and ps and 'roi' in ps[0]:
            body.append(f"<h3>Backtest terpisah per koin (modal ${INITIAL_BALANCE:g} masing-masing)</h3><table><tr><th>Koin</th><th>Trade</th><th>Menang/Kalah</th><th>WR</th><th>R</th><th>Saldo akhir</th><th>ROI</th><th>Max DD</th></tr>")
            for r in ps:
                c_ = 'pos' if r['total_r'] >= 0 else 'neg'
                body.append(f"<tr><td>{r['symbol']}</td><td>{r['n']}</td><td>{r['tp']}/{r['sl']}</td><td>{r['wr']:.0f}%</td><td class='{c_}'>{r['total_r']:+.2f}</td><td class='{c_}'>${r['final']:.2f}</td><td class='{c_}'>{r['roi']:+.1f}%</td><td>{r['mdd']:.1f}%</td></tr>")
        else:
            body.append("<h3>Per Koin</h3><table><tr><th>Koin</th><th>Trade</th><th>Menang/Kalah</th><th>WR</th><th>R</th><th>Profit</th></tr>")
            for r in ps:
                c_ = 'pos' if r['total_r'] >= 0 else 'neg'
                body.append(f"<tr><td>{r['symbol']}</td><td>{r['n']}</td><td>{r['tp']}/{r['sl']}</td><td>{r['wr']:.0f}%</td><td class='{c_}'>{r['total_r']:+.2f}</td><td class='{c_}'>${r['profit']:.2f}</td></tr>")
        body.append("</table>")
    body.append("<h3>Log</h3><pre>" + '\n'.join(log_cp).replace('<', '&lt;') + "</pre>")
    css = ("body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;background:#0f1419;color:#e6e6e6;margin:0;padding:14px;max-width:900px}"
           "h2,h3{margin:.6em 0 .3em}a{color:#6cb6ff}.note{background:#1a2230;border-left:3px solid #6cb6ff;padding:8px 10px;font-size:13px;margin:8px 0}"
           ".cards{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0}.c{background:#1a2230;border-radius:8px;padding:8px;text-align:center}"
           ".c span{display:block;font-size:11px;color:#9aa4b2}.c b{font-size:17px}.pos{color:#3fb950}.neg{color:#f85149}"
           "table{border-collapse:collapse;width:100%;font-size:12px}th,td{padding:5px 6px;border-bottom:1px solid #263041;text-align:right}th:first-child,td:first-child{text-align:left}"
           ".small{font-size:13px;color:#b8c0cc}pre{background:#0b0f14;padding:8px;font-size:11px;overflow:auto;max-height:320px;white-space:pre-wrap}")
    html = f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>{refresh}<title>Backtest {NS_MODE}</title><style>{css}</style></head><body>{''.join(body)}</body></html>"
    return html.encode('utf-8')

# ============================================================
# HTTP HANDLER + ENTRY POINT
# ============================================================
class _Handler(BaseHTTPRequestHandler):
    def _send(self, body, ctype, filename=None):
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        if filename:                                                              # paksa DOWNLOAD (bukan dibuka di browser)
            self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path); path = u.path; view = 'view=1' in (u.query or '')
        if path == '/trades.txt':                                                  # default = download; /trades.txt?view=1 = lihat di browser
            return self._send(_trades_txt(), 'text/plain; charset=utf-8', None if view else f'trades_{NS_MODE}.txt')
        if path == '/struktur.txt':                                                 # struktur H1 (tanpa trade); ?coin=FARTCOINUSDT untuk satu koin
            cn = [q.split('=', 1)[1] for q in (u.query or '').split('&') if q.startswith('coin=')]
            return self._send(_struct_txt(cn[0] if cn else None), 'text/plain; charset=utf-8', None if view else f'struktur_h1_{NS_MODE}.txt')
        if path == '/ringkasan.txt':
            return self._send(_ringkasan_txt(), 'text/plain; charset=utf-8', None if view else f'ringkasan_{NS_MODE}.txt')
        if path == '/logs':
            with _lock:
                body = '\n'.join(_log).encode('utf-8')
            return self._send(body, 'text/plain; charset=utf-8')
        return self._send(_render_html(), 'text/html; charset=utf-8')

    def log_message(self, *_):
        pass


if __name__ == '__main__':
    threading.Thread(target=_run, daemon=True).start()
    server = HTTPServer(('0.0.0.0', PORT), _Handler)
    print(f"🌐 Server running on port {PORT}", flush=True)
    server.serve_forever()
