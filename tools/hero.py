"""Foto hero siang dan malam: samakan letak, perpanjang langit, dan buat peta untuk gerak.

Keluaran tiap bentuk (lebar, tegak):
  <b>-siang.webp, <b>-malam.webp   foto tajam dengan langit yang sudah diperpanjang
  <b>-padam.webp                   malam tanpa lampu (kecil, dipakai sebelum lampu menyala)
  <b>-peta.webp                    R langit-dalam, G air, B daerah yang kena cahaya lampu
  <b>-giliran.webp (tanpa rugi)    R tepi langit, G giliran lampu menyala, B lampu server
"""
import os, sys
import cv2
import numpy as np
from PIL import Image

OUT = 'hero'
os.makedirs(OUT, exist_ok=True)
BENTUK = {
    'lebar': dict(siang='penuh/siang-rinci.png', malam='penuh/malam-rinci.png', sama=True, w=2560, h=1280, atas=768, antena=(.815, .875)),
    'tegak': dict(siang='penuh/siang-tegak-x4.png', malam='penuh/malam-tegak-x4.png', w=1290, h=2293, atas=560, antena=(.79, .865)),
}


def siap(i):
    return cv2.createCLAHE(4, (12, 12)).apply(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY))


def samakan(d, m):
    k = 2
    a, b = (cv2.resize(x, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) for x in (d, m))
    s = cv2.SIFT_create(12000)
    ka, da = s.detectAndCompute(siap(a), None)
    kb, db = s.detectAndCompute(siap(b), None)
    pas = [x for x, y in cv2.BFMatcher().knnMatch(db, da, k=2) if x.distance < 0.82 * y.distance]
    A = np.float32([kb[x.queryIdx].pt for x in pas])
    B = np.float32([ka[x.trainIdx].pt for x in pas])
    near = np.hypot(*(A - B).T) < 36
    A, B = A[near] * k, B[near] * k
    M, ok = cv2.findHomography(A, B, cv2.RANSAC, 5)
    sisa = np.abs(cv2.perspectiveTransform(A[:, None], M)[:, 0] - B)[ok.ravel() == 1]
    print('  titik', len(A), 'dipakai', int(ok.sum()), 'selisih', np.round(np.median(sisa, 0), 2), 'px')
    return cv2.warpPerspective(m, M, (d.shape[1], d.shape[0]), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def peta_langit(d, batas):
    """Langit: biru atau putih terang yang menyambung dari tepi atas."""
    b, g, r = [d[..., i].astype(float) for i in range(3)]
    c = ((b > r - 6) & (b > 118) & (b + g + r > 330)).astype('uint8')
    rendah = int(d.shape[0] * (.40 if d.shape[1] > d.shape[0] else .50))
    c[rendah:] &= ((b + g + r > 470) & (b - r > 18))[rendah:].astype('uint8')
    c[batas:] = 0
    c = cv2.morphologyEx(c, cv2.MORPH_OPEN, np.ones((3, 3), 'uint8'))
    n, lab = cv2.connectedComponents(c)
    atas = np.unique(lab[0][lab[0] > 0])
    return np.isin(lab, atas).astype('uint8') * 255


def perpanjang(img, antena, e, malam):
    """Langit di atas foto: pantulan jalur atas tanpa antena, lalu larut ke warna langit."""
    h, w = img.shape[:2]
    n = min(int(h * 0.2), e)
    jalur = img[:n].astype('float32')
    x0, x1 = int(antena[0] * w), int(antena[1] * w)
    tepi = 14
    kiri, kanan = jalur[:, x0 - tepi:x0].mean(1), jalur[:, x1:x1 + tepi].mean(1)
    s = np.linspace(0, 1, x1 - x0)[None, :, None]
    isi = kiri[:, None] * (1 - s) + kanan[:, None] * s
    isi += jalur[:, x0 - (x1 - x0) - tepi:x0 - tepi][:, ::-1] - cv2.GaussianBlur(jalur[:, x0 - (x1 - x0) - tepi:x0 - tepi][:, ::-1], (0, 0), 24)
    bl = np.clip(np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 10, 0, 1)[None, :, None]
    jalur[:, x0:x1] = jalur[:, x0:x1] * (1 - bl) + isi * bl
    cermin = jalur[np.clip(np.arange(e), 0, n - 1)]
    kolom = cv2.GaussianBlur(jalur[:40].mean(0, keepdims=True), (0, 0), w * 0.16)
    u = (np.arange(e) / e)[:, None, None]
    rata = kolom * (1 - u * (0.42 if malam else 0.16))
    a = np.clip(np.arange(e) / (n * 0.92), 0, 1)
    a = (a * a * (3 - 2 * a))[:, None, None]
    out = cermin * (1 - a) + rata * a
    r = np.random.default_rng(7)
    if malam:
        bintang = np.zeros((e, w), 'float32')
        for _ in range(int(e * w / 1500)):
            y, x = r.integers(2, e - 2), r.integers(2, w - 2)
            bintang[y, x] += r.exponential(34)
        bintang = cv2.GaussianBlur(bintang, (0, 0), 0.85) * 3.2
        kabut = cv2.GaussianBlur(r.normal(0, 1, (e // 4, w // 4)).astype('float32'), (0, 0), 16)
        kabut = cv2.resize(kabut, (w, e), interpolation=cv2.INTER_CUBIC) * 60
        out = out + (bintang[..., None] * [1.0, .92, .82] + kabut[..., None] * [1.0, .6, .35]) * a
    out = out + r.normal(0, 1.1, out.shape)
    return np.vstack([np.clip(out[::-1], 0, 255), img.astype(float)]).clip(0, 255).astype('uint8')


def giliran_lampu(inti, air, garis):
    """Tiap kelompok lampu mendapat giliran acak; pantulannya di air mengikuti lampu di atasnya."""
    h, w = inti.shape
    r = np.random.default_rng(11)
    lembut = cv2.GaussianBlur(inti.astype('float32'), (0, 0), 2.4)
    puncak = (lembut >= cv2.dilate(lembut, np.ones((11, 11), 'uint8')) - 1e-3) & (lembut > 46)
    n, lab = cv2.connectedComponents(puncak.astype('uint8'))
    nilai = np.concatenate([[0], r.permutation(np.linspace(0.04, 1, max(n - 1, 1)))])
    benih = np.where(puncak, 0, 255).astype('uint8')
    _, dekat = cv2.distanceTransformWithLabels(benih, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(benih == 0)
    peta = np.zeros(dekat.max() + 1)
    peta[dekat[ys, xs]] = nilai[lab[ys, xs]]
    g = peta[dekat]
    print('  lampu', n - 1)
    for x in range(w):
        y0 = garis[x]
        if y0 < h:
            g[y0:, x] = np.where(air[y0:, x] > 10, g[max(y0 - 6, 0), x], g[y0:, x])
    return g


def kerjakan(nama, o):
    print(nama)
    W, H = o['w'], o['h']
    d = cv2.resize(cv2.imread(o['siang']), (W, H), interpolation=cv2.INTER_AREA)
    m = cv2.resize(cv2.imread(o['malam']), (W, H), interpolation=cv2.INTER_AREA)
    if not o.get('sama'):
        m = samakan(d, m)
    tajam = lambda i, q: np.clip(i.astype('float32') + (i.astype('float32') - cv2.GaussianBlur(i.astype('float32'), (0, 0), 1.1)) * q, 0, 255).astype('uint8')
    d, m = (tajam(d, .30), tajam(m, .30)) if nama == 'lebar' else (tajam(d, .55), tajam(m, .45))
    s = W / 2560 if nama == 'lebar' else W / 1290
    if nama == 'lebar':
        buang = np.zeros((H, W), 'uint8')
        for g_ in ([(1076, 1062), (1106, 1080), (1138, 1114), (1162, 1150), (1178, 1190)], [(1136, 1074), (1152, 1104), (1168, 1150), (1180, 1196)]):
            cv2.polylines(buang, [np.array(g_, np.int32)], False, 255, 17)
        d, m = (cv2.inpaint(x, buang, 7, cv2.INPAINT_TELEA) for x in (d, m))
    px = lambda *t: [(int(x * W), int(y * H)) for x, y in t]
    if nama == 'lebar':
        langit = peta_langit(d, int(H * 0.62))
        cv2.fillPoly(langit, [np.array(px((.2146, .497), (.266, .497), (.286, .507), (.328, .537), (.328, .72), (.2146, .72)), np.int32)], 0)
        ketat = (d[..., 0].astype(int) - d[..., 2] > 26) & (d.astype(int).sum(-1) > 500)
        langit[int(.5 * H):, :int(.217 * W)] &= (ketat[int(.5 * H):, :int(.217 * W)] * 255).astype('uint8')
        langit[int(.56 * H):, :int(.217 * W)] = 0
        poli = [(0, 932), (270, 938), (600, 918), (640, 906), (800, 901), (1030, 898), (1155, 882), (1162, 850), (1400, 840), (1425, 830), (1660, 830), (1680, 847), (1940, 849), (1940, 886), (1980, 894), (1980, 925), (1900, 985), (1750, 1030), (1600, 1085), (1500, 1120), (1400, 1150), (1240, 1170), (1040, 1225), (880, 1235), (780, 1270), (600, 1280), (0, 1280)]
        pantai = [(600, 1275), (780, 1205), (880, 1168), (1040, 1160), (1120, 1130), (1240, 1105), (1300, 1082), (1400, 1078), (1500, 1052), (1600, 1025), (1680, 985), (1750, 970), (1850, 950), (1900, 935), (1985, 925)]
        hutan = int(.565 * H)
    else:
        langit = peta_langit(d, int(H * 0.60))
        langit[int(.556 * H):, int(.25 * W):int(.42 * W)] = 0
        poli = [(0, 1525), (300, 1514), (450, 1508), (520, 1502), (690, 1506), (755, 1490), (760, 1445), (806, 1442), (806, 1518), (866, 1522), (880, 1570), (896, 1600), (896, 1700), (912, 1712), (900, 1800), (780, 1850), (700, 1875), (620, 1910), (560, 1945), (450, 1965), (380, 2005), (280, 2035), (150, 2055), (50, 2085), (0, 2095)]
        pantai = [(0, 2040), (50, 2030), (150, 2000), (280, 1980), (380, 1950), (450, 1910), (560, 1890), (620, 1855), (700, 1820), (780, 1795), (880, 1760), (905, 1740)]
        hutan = int(.60 * H)
    langit = cv2.morphologyEx(langit, cv2.MORPH_CLOSE, np.ones((5, 5), 'uint8'))
    air = np.zeros((H, W), 'uint8')
    cv2.fillPoly(air, [np.array(poli, np.int32)], 255)
    # rumput tepi depan: hijau di sekitar garis pantai
    f = d.astype(int)
    hijau = ((f[..., 1] > f[..., 0] + 8) & (f[..., 1] > 46)).astype('uint8') * 255
    garis_pantai = np.zeros_like(air)
    cv2.polylines(garis_pantai, [np.array(pantai, np.int32)], False, 255, 3)
    jauh_pantai = cv2.distanceTransform(255 - garis_pantai, cv2.DIST_L2, 5)
    xs_ = np.arange(W)
    yp = np.interp(xs_, [x for x, _ in pantai], [y for _, y in pantai], left=H * 2 if nama == 'lebar' else pantai[0][1], right=pantai[-1][1])
    bawah = np.arange(H)[:, None] > yp[None, :] - 95 * s
    # garis pantai yang halus: baris rumput pertama di tiap kolom
    ada = np.where((xs_ >= pantai[0][0]) & (xs_ <= pantai[-1][0]))[0]
    kol = hijau.astype('float32') / 255
    padatnya = cv2.blur(kol, (9, 21), anchor=(4, 0))
    tepi_y = np.full(W, H * 2.0)
    for x in ada:
        y0, y1 = int(max(0, yp[x] - 70 * s)), int(min(H - 1, yp[x] + 90 * s))
        k_ = np.where(padatnya[y0:y1, x] > .62)[0]
        tepi_y[x] = y0 + k_[0] if len(k_) else min(yp[x], H - 1)
    nilai_ = tepi_y[ada].astype('float32')
    jendela = int(45 * s) | 1
    pad_ = np.pad(nilai_, jendela, mode='edge')
    med = np.array([np.median(pad_[i:i + 2 * jendela + 1]) for i in range(len(nilai_))], 'float32')
    med = cv2.GaussianBlur(med[None, :], (0, 0), 16 * s)[0]
    med += cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, len(med)).astype('float32')[None, :], (0, 0), 7 * s)[0] * 11 * s
    tepi_y[ada] = med + 3 * s
    darat = np.arange(H)[:, None] > tepi_y[None, :]
    padat = np.where(darat, 0, air).astype('uint8')
    n_, lab_, st_, _ = cv2.connectedComponentsWithStats(padat)
    padat = np.where(lab_ == 1 + st_[1:, cv2.CC_STAT_AREA].argmax(), 255, 0).astype('uint8')
    rumput = cv2.morphologyEx(hijau, cv2.MORPH_OPEN, np.ones((2, 2), 'uint8'))
    air = np.where((rumput > 0) & bawah, 0, padat).astype('uint8')
    biru = ((f[..., 0] > f[..., 1] + 4) & (f[..., 0] > f[..., 2] + 14))

    # ---------- tepi sungai: tanah basah di antara rumput dan air ----------
    ke_air = cv2.distanceTransform(255 - padat, cv2.DIST_L2, 5)
    ke_darat = cv2.distanceTransform(padat, cv2.DIST_L2, 5)
    ujung = np.clip((pantai[-1][0] - 26 * s - np.arange(W)) / (40 * s), 0, 1)[None, :]
    daerah = cv2.GaussianBlur((bawah & (jauh_pantai < 60 * s)).astype('float32'), (0, 0), 8) * ujung
    yy_ = np.arange(H)[:, None] / H
    y_atas, y_bawah = (.72, 1.0) if nama == 'lebar' else (.76, .90)
    dekatnya = np.clip((yy_ - y_atas) / (y_bawah - y_atas), 0, 1)
    tebal = (9 + 15 * dekatnya) * (1.0 if nama == 'lebar' else 1.2)
    rn = np.random.default_rng(3)
    kasar = cv2.resize(cv2.GaussianBlur(rn.normal(0, 1, (H // 6, W // 6)).astype('float32'), (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC) * 2.2
    halus_ = cv2.GaussianBlur(rn.normal(0, 1, (H, W)).astype('float32'), (0, 0), 1.0) * 2.0
    lebar_ = tebal * np.clip(.95 + .55 * kasar, .25, 2.0)
    alfa = np.clip((lebar_ - ke_air) / 2.6, 0, 1) * (ke_air > 0) * daerah
    isi_biru = cv2.GaussianBlur((biru & darat & (ke_air < 60 * s)).astype('float32'), (0, 0), 1.5)
    alfa = np.maximum(alfa, np.clip(isi_biru * 1.6, 0, 1) * daerah)
    bilah = np.clip((f[..., 1] - 120) / 60, 0, 1) * np.clip((halus_ + .2) * 1.2, 0, 1)
    alfa = alfa * (1 - .8 * bilah * np.clip(ke_air / np.maximum(lebar_, 1), 0, 1))
    basah = np.clip(1 - ke_air / np.maximum(lebar_, 1), 0, 1)
    warna_d = np.array([70, 98, 124], 'float32') * (1.12 - .42 * basah[..., None]) * np.clip(1 + .16 * halus_[..., None] + .14 * kasar[..., None], .5, 1.6)
    warna_m = np.array([30, 24, 20], 'float32') * (1.0 - .40 * basah[..., None]) * np.clip(1 + .18 * halus_[..., None], .5, 1.6)
    d = (d * (1 - alfa[..., None]) + warna_d * alfa[..., None]).clip(0, 255).astype('uint8')
    m = (m * (1 - alfa[..., None]) + warna_m * alfa[..., None]).clip(0, 255).astype('uint8')
    # bayangan tebing di air
    teduh = (1 - .38 * np.exp(-ke_darat / (tebal * .75)) * (padat > 0) * daerah)[..., None]
    d = (d * teduh).astype('uint8')
    m = (m * teduh).astype('uint8')

    e = o['atas']
    ds, ms = perpanjang(d, o['antena'], e, False), perpanjang(m, o['antena'], e, True)
    simpan(f'{nama}-siang', ds, 86)
    simpan(f'{nama}-malam', ms, 88)
    kecil = (1600, round(1600 * (H + e) / W)) if nama == 'lebar' else (860, round(860 * (H + e) / W))
    simpan(f'{nama}-siang-kecil', ds, 84, kecil)
    simpan(f'{nama}-malam-kecil', ms, 86, kecil)

    # ---------- malam tanpa lampu: warna siang yang dipetakan ke malam di tempat tak berlampu ----------
    k = (1280, 640) if nama == 'lebar' else (645, 1146)
    dk, mk = (cv2.resize(x, k, interpolation=cv2.INTER_AREA).astype('float32') for x in (d, m))
    ak, lk = (cv2.resize(x, k, interpolation=cv2.INTER_AREA) for x in (air, langit))
    hangat = np.clip((mk[..., 2] - mk[..., 0] - 6) / 46, 0, 1)
    led = np.clip((np.maximum(mk[..., 1], mk[..., 0]) - mk[..., 2] - 46) / 70, 0, 1)
    xx, yy = np.meshgrid(np.arange(k[0]) / k[0], np.arange(k[1]) / k[1])
    kotak = (xx > .85) & (xx < .94) & (yy > .50) & (yy < .70) if nama == 'lebar' else (xx > .80) & (xx < .95) & (yy > .64) & (yy < .75)
    led = led * kotak
    terang = np.clip((mk.max(-1) - 70) / 90, 0, 1)
    kena = np.clip(cv2.GaussianBlur(cv2.dilate(np.maximum(hangat * np.clip(mk.max(-1) / 60, 0, 1), led), np.ones((5, 5))), (0, 0), 3.2) * 1.5, 0, 1)
    kena = np.where(ak > 128, np.clip(kena * 1.7, 0, 1), kena)
    kena[lk > 128] = 0
    padam = mk.copy()
    L = dk.mean(-1, keepdims=True)
    for bagian in (ak > 128, ak <= 128):
        pilih = bagian & (kena < .04) & (lk < 128)
        for c in range(3):
            X = np.stack([np.ones(pilih.sum()), np.log(L[pilih][:, 0] + 4), np.log(dk[..., c][pilih] + 4)], 1)
            y = np.log(mk[..., c][pilih] + 2)
            w = np.linalg.lstsq(X, y, rcond=None)[0]
            semua = np.exp(w[0] + w[1] * np.log(L[..., 0] + 4) + w[2] * np.log(dk[..., c] + 4)) - 2
            padam[..., c][bagian] = semua[bagian]
    if nama == 'lebar' or nama == 'tegak':
        # air tanpa lampu: haluskan ke arah tegak supaya bekas pantulan hilang
        halus = cv2.GaussianBlur(padam, (0, 0), 4)
        padam = np.where((ak > 128)[..., None], halus, padam)
    abu = padam.mean(-1, keepdims=True) * np.array([1.42, .98, .60], 'float32')
    padam = padam * .30 + abu * .70
    p = mk * (1 - kena[..., None]) + padam * kena[..., None]
    p = np.minimum(p, mk + 6).clip(0, 255)
    simpan(f'{nama}-padam', p.clip(0, 255).astype('uint8'), 74)

    # ---------- peta ----------
    tiang = lk.copy()
    tiang[:int(k[1] * (.30 if nama == 'lebar' else .56)), int(o['antena'][0] * k[0]):int(o['antena'][1] * k[0])] = 0
    dalam = cv2.GaussianBlur(cv2.erode(tiang, np.ones((17, 17), 'uint8')), (0, 0), 12)
    ah = cv2.GaussianBlur(ak, (0, 0), 1.1)
    pk = cv2.resize(padat, k, interpolation=cv2.INTER_AREA)
    pk = (pk > 127).astype('uint8') * 255
    masuk = cv2.distanceTransform(pk, cv2.DIST_L2, 5)
    dk_ = cv2.resize(daerah, k, interpolation=cv2.INTER_AREA)
    simpan(f'{nama}-tepi', np.dstack([np.zeros(pk.shape, 'uint8'), (np.clip(dk_, 0, 1) * 255).astype('uint8'), np.clip(masuk * 8, 0, 255).astype('uint8')]), 90)
    simpan(f'{nama}-peta', np.dstack([(kena * 255).astype('uint8'), ah, dalam]), 84)
    garis = np.array([np.where(ak[:, x] > 128)[0][0] if (ak[:, x] > 128).any() else k[1] for x in range(k[0])])
    inti = (np.clip(hangat * terang * 2, 0, 1) * 255).astype('uint8')
    inti[(ak > 10) | (lk > 128)] = 0
    g = giliran_lampu(inti, ak, garis)
    rumah = (xx > .70) if nama == 'lebar' else (xx > .60) & (yy > .5)
    g = np.where(rumah & (ak < 10), .34, g)
    g = np.where(ak > 10, cv2.GaussianBlur(g, (0, 0), 7), cv2.GaussianBlur(g, (0, 0), 2.2))
    gm = np.dstack([(led * 255).astype('uint8'), (g * 255).astype('uint8'), cv2.GaussianBlur(lk, (0, 0), .6)])
    Image.fromarray(gm[..., ::-1]).save(f'{OUT}/{nama}-giliran.webp', lossless=True, method=6)
    for x in sorted(os.listdir(OUT)):
        if x.startswith(nama):
            print('  ', x, os.path.getsize(f'{OUT}/{x}') // 1024, 'KB')
    z = lambda im: cv2.resize(im, k)
    cv2.imwrite(f'cek/pantai-{nama}.jpg', d[900:1280, 500:2060] if nama == 'lebar' else d[1400:2120, :1000])
    cv2.imwrite(f'cek/airnya-{nama}.jpg', np.where((air > 0)[..., None], (d * .5 + np.array([120, 0, 120])).clip(0, 255), d).astype('uint8')[780:1280, 300:2160] if nama == 'lebar' else np.where((air > 0)[..., None], (d * .5 + np.array([120, 0, 120])).clip(0, 255), d).astype('uint8')[1400:2120, :1000])
    cv2.imwrite(f'cek/hero-{nama}.jpg', np.hstack([z(ds), z(ms)]) if nama == 'tegak' else np.vstack([z(ds), z(ms)]))
    cv2.imwrite(f'cek/hero-{nama}-peta.jpg', np.hstack([np.dstack([(kena * 255).astype('uint8'), ah, lk]), p.astype('uint8'), np.dstack([(g * 255).astype('uint8')] * 3)]) if nama == 'tegak' else np.vstack([np.dstack([(kena * 255).astype('uint8'), ah, lk]), p.astype('uint8'), np.dstack([(g * 255).astype('uint8')] * 3)]))


def simpan(n, bgr, q, ukuran=None):
    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    if ukuran:
        im = im.resize(ukuran, Image.LANCZOS)
    im.save(f'{OUT}/{n}.webp', quality=q, method=6)


for n in sys.argv[1:] or BENTUK:
    kerjakan(n, BENTUK[n])
