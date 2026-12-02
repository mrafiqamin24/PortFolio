"""Perbesar 4x dengan Real-ESRGAN (bobot resmi xinntao, lisensi BSD-3) di CPU, per petak."""
import sys, time, cv2, numpy as np, torch
from torch import nn
import torch.nn.functional as F


class RDB(nn.Module):
    def __init__(s, nf=64, gc=32):
        super().__init__()
        for i in range(5):
            setattr(s, f'conv{i + 1}', nn.Conv2d(nf + i * gc, gc if i < 4 else nf, 3, 1, 1))

    def forward(s, x):
        f = [x]
        for i in range(4):
            f.append(F.leaky_relu(getattr(s, f'conv{i + 1}')(torch.cat(f, 1)), 0.2))
        return s.conv5(torch.cat(f, 1)) * 0.2 + x


class RRDB(nn.Module):
    def __init__(s):
        super().__init__()
        s.rdb1, s.rdb2, s.rdb3 = RDB(), RDB(), RDB()

    def forward(s, x):
        return s.rdb3(s.rdb2(s.rdb1(x))) * 0.2 + x


class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.conv_first = nn.Conv2d(3, 64, 3, 1, 1)
        s.body = nn.Sequential(*[RRDB() for _ in range(23)])
        for n in ('conv_body', 'conv_up1', 'conv_up2', 'conv_hr'):
            setattr(s, n, nn.Conv2d(64, 64, 3, 1, 1))
        s.conv_last = nn.Conv2d(64, 3, 3, 1, 1)

    def forward(s, x):
        f = s.conv_first(x)
        f = f + s.conv_body(s.body(f))
        f = F.leaky_relu(s.conv_up1(F.interpolate(f, scale_factor=2)), 0.2)
        f = F.leaky_relu(s.conv_up2(F.interpolate(f, scale_factor=2)), 0.2)
        return s.conv_last(F.leaky_relu(s.conv_hr(f), 0.2))


net = Net().eval()
w = torch.load('bobot/RealESRGAN_x4plus.pth', map_location='cpu', weights_only=True)
net.load_state_dict(w.get('params_ema', w), strict=True)
net = net.to(memory_format=torch.channels_last)

T, P = 256, 12
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    t0 = time.time()
    im = cv2.imread(src)[..., ::-1].astype('float32') / 255
    H, W = im.shape[:2]
    out = np.zeros((H * 4, W * 4, 3), 'float32')
    pad = np.pad(im, ((P, P), (P, P), (0, 0)), 'reflect')
    with torch.inference_mode():
        for y in range(0, H, T):
            for x in range(0, W, T):
                h, w_ = min(T, H - y), min(T, W - x)
                q = torch.from_numpy(pad[y:y + h + 2 * P, x:x + w_ + 2 * P].copy()).permute(2, 0, 1)[None]
                r = net(q.to(memory_format=torch.channels_last))[0].permute(1, 2, 0).numpy()
                out[y * 4:(y + h) * 4, x * 4:(x + w_) * 4] = r[P * 4:(P + h) * 4, P * 4:(P + w_) * 4]
    cv2.imwrite(dst, (np.clip(out, 0, 1)[..., ::-1] * 255 + 0.5).astype('uint8'))
    print(dst, out.shape, round(time.time() - t0), 'detik', flush=True)
