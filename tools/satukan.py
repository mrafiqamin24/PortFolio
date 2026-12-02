"""Satukan dua potongan rinci ke foto siang utama, lalu pindahkan detailnya ke foto malam."""
import cv2
import numpy as np

W, H = 3840, 1920
dasar = cv2.resize(cv2.imread('penuh/siang-1200-x4.png'), (W, H), interpolation=cv2.INTER_AREA)
malam = cv2.resize(cv2.imread('penuh/malam-1200-x4.png'), (W, H), interpolation=cv2.INTER_AREA)


def siap(i):
    return cv2.createCLAHE(3, (10, 10)).apply(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY))


def cocok(src, tujuan, batas):
    """Homografi titik ciri, lalu aliran rapat supaya letaknya sama persis."""
    s = cv2.SIFT_create(14000)
    k = 2
    a, b = cv2.resize(tujuan, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA), cv2.resize(src, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
    ka, da = s.detectAndCompute(siap(a), None)
    kb, db = s.detectAndCompute(siap(b), None)
    p = [x for x, y in cv2.BFMatcher().knnMatch(db, da, k=2) if x.distance < .82 * y.distance]
    A, B = np.float32([kb[x.queryIdx].pt for x in p]) * k, np.float32([ka[x.trainIdx].pt for x in p]) * k
    n = np.hypot(*(A - B).T) < batas
    A, B = A[n], B[n]
    M, ok = cv2.findHomography(A, B, cv2.RANSAC, 8)
    print('titik', len(A), 'dipakai', int(ok.sum()), 'geser', np.round(np.median(np.abs(A - B), 0), 1))
    h, w = tujuan.shape[:2]
    r = cv2.warpPerspective(src, M, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    sah = cv2.warpPerspective(np.full(src.shape[:2], 255, 'uint8'), M, (w, h))
    # aliran rapat pada ukuran kecil
    q = 4
    ga, gb = (cv2.GaussianBlur(siap(cv2.resize(x, (w // q, h // q), interpolation=cv2.INTER_AREA)), (0, 0), 1.0) for x in (tujuan, r))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fl = dis.calc(ga, gb, None)
    fl = np.dstack([cv2.medianBlur(fl[..., i], 5) for i in range(2)])
    fl = cv2.GaussianBlur(fl, (0, 0), 3.0)
    print('aliran p50/p95/p99', np.round(np.percentile(np.hypot(*np.moveaxis(fl, -1, 0)) * q, [50, 95, 99]), 1))
    fl = cv2.resize(fl, (w, h), interpolation=cv2.INTER_CUBIC) * q
    gx, gy = np.meshgrid(np.arange(w, dtype='float32'), np.arange(h, dtype='float32'))
    r2 = cv2.remap(r, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # bagian yang tetap tidak cocok dikembalikan ke foto utama
    lo = lambda x: cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype('float32'), (0, 0), 9)
    beda = np.abs(lo(r2) - lo(tujuan))
    cocoknya = np.clip(1 - (beda - 26) / 22, 0, 1)
    return r2, cv2.GaussianBlur(cocoknya, (0, 0), 12) * (cv2.GaussianBlur(sah, (0, 0), 3) / 255.0)


hasil = dasar.astype('float32')
for nama, (x0, y0, x1, y1), masuk in (
    ('kiri', (0, int(H / 3), W // 2, H), (0, 150, 220, 0)),
    ('kanan', (int(.4875 * W), int(.18 * H), W, H), (200, 160, 0, 0)),
):
    pot = cv2.imread(f'penuh/{nama}-x.png')
    t = hasil[y0:y1, x0:x1].clip(0, 255).astype('uint8')
    h, w = t.shape[:2]
    pot = cv2.resize(pot, (w, h), interpolation=cv2.INTER_AREA)
    r, c = cocok(pot, t, 120)
    # warna disamakan dengan foto utama (frekuensi rendah), detailnya dari potongan
    low = lambda i: cv2.GaussianBlur(i.astype('float32'), (0, 0), 40)
    r = (r.astype('float32') - low(r)) + low(t) * .85 + low(r) * .15
    tepi = np.ones((h, w), 'float32')
    ki, at, ka, ba = masuk
    if ki:
        tepi *= np.clip(np.arange(w) / ki, 0, 1)[None, :]
    if at:
        tepi *= np.clip(np.arange(h) / at, 0, 1)[:, None]
    if ka:
        tepi *= np.clip(np.arange(w)[::-1] / ka, 0, 1)[None, :]
    tepi = tepi * tepi * (3 - 2 * tepi)
    m = (tepi * c)[..., None]
    print(nama, 'terpakai', round(float((c > .5).mean()), 3))
    hasil[y0:y1, x0:x1] = t * (1 - m) + r * m
siang = hasil.clip(0, 255).astype('uint8')
cv2.imwrite('penuh/siang-rinci.png', siang)

# malam: samakan ke siang lama, lalu detail terang-gelap siang dikalikan ke malam
s = cv2.SIFT_create(12000)
k = 2
a, b = (cv2.resize(x, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) for x in (dasar, malam))
cl = lambda i: cv2.createCLAHE(4, (12, 12)).apply(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY))
ka, da = s.detectAndCompute(cl(a), None)
kb, db = s.detectAndCompute(cl(b), None)
p = [x for x, y in cv2.BFMatcher().knnMatch(db, da, k=2) if x.distance < .82 * y.distance]
A, B = np.float32([kb[x.queryIdx].pt for x in p]) * k, np.float32([ka[x.trainIdx].pt for x in p]) * k
n = np.hypot(*(A - B).T) < 50
M, ok = cv2.findHomography(A[n], B[n], cv2.RANSAC, 6)
print('malam', int(n.sum()), int(ok.sum()))
mm = cv2.warpPerspective(malam, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype('float32')
L = cv2.cvtColor(siang, cv2.COLOR_BGR2GRAY).astype('float32') + 8
L0 = cv2.cvtColor(dasar, cv2.COLOR_BGR2GRAY).astype('float32') + 8
halus = cv2.GaussianBlur(L, (0, 0), 7)
halus0 = cv2.GaussianBlur(L0, (0, 0), 7)
rasio = np.clip((L / halus) / np.clip(L0 / halus0, .6, 1.6), .5, 1.9)   # detail yang baru saja ditambahkan
rasio = rasio ** .9 * np.clip(L / halus, .6, 1.5) ** .35
langit = np.zeros((H, W), 'float32')
langit[:int(.5 * H)] = 1
bb, gg, rr = [siang[..., i].astype('float32') for i in range(3)]
lang = cv2.GaussianBlur(((bb > rr + 20) & (bb > 140)).astype('float32'), (0, 0), 2)
air = np.zeros((H, W), 'uint8')
cv2.fillPoly(air, [np.array([(0, 1398), (900, 1377), (1545, 1347), (1743, 1275), (2490, 1245), (2910, 1273), (2960, 1390), (2400, 1620), (1560, 1830), (900, 1920), (0, 1920)], np.int32)], 255)
air = cv2.GaussianBlur(air, (0, 0), 6) / 255.0
kuat = (1 - lang * (np.arange(H)[:, None] < .56 * H)) * (1 - .75 * air)
terang = np.clip(1 - (mm.max(-1) - 205) / 45, 0, 1)      # lampu yang sudah silau dibiarkan
g = 1 + (rasio - 1) * (kuat * terang)
out = mm * g[..., None]
cv2.imwrite('penuh/malam-rinci.png', out.clip(0, 255).astype('uint8'))
z = lambda i, x, y, w, h: i[y:y + h, x:x + w]
A = np.hstack([z(dasar, 2900, 900, 900, 700), z(siang, 2900, 900, 900, 700)])
B_ = np.hstack([z(dasar, 250, 850, 900, 500), z(siang, 250, 850, 900, 500)])
C = np.hstack([z(mm.clip(0, 255).astype('uint8'), 2900, 900, 900, 700), z(out.clip(0, 255).astype('uint8'), 2900, 900, 900, 700)])
cv2.imwrite('cek/rinci.jpg', np.vstack([A, B_, C]), [1, 90])
