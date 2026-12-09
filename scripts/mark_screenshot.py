#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""স্ক্রিনশটে সমস্যার জায়গায় লাল বাক্স আঁকে। শুধু Python 3-এর নিজের লাইব্রেরি লাগে, আর কিছু নয়।

ব্যবহার:
    python3 mark_screenshot.py <in.png> <out.png> --box x1,y1,x2,y2 [--box ...]
    python3 mark_screenshot.py in.png out.png --box "[84,1210][996,1330]"   # UI dump-এর bounds হুবহু

ইনপুট: PNG, 8-bit RGB বা RGBA, interlace ছাড়া (adb screencap আর simctl screenshot এটাই দেয়)।
সফল হলে exit 0 আর এক লাইন "OK ..."; না পারলে exit 1 আর কারণ। আসল ফাইল কখনো বদলায় না।
"""
import argparse
import re
import struct
import sys
import zlib

SIG = b"\x89PNG\r\n\x1a\n"


def fail(msg):
    print("FAIL " + msg)
    sys.exit(1)


def read_png(path):
    data = open(path, "rb").read()
    if data[:8] != SIG:
        fail("PNG নয় (JPG হলে আসল PNG স্ক্রিনশট থেকে মার্ক করুন): " + path)
    pos, idat, ihdr = 8, [], None
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
        pos += 12 + length
    if not ihdr:
        fail("IHDR নেই")
    w, h, depth, ctype, _, _, interlace = ihdr
    if depth != 8 or ctype not in (2, 6) or interlace:
        fail("এই PNG ধরন সমর্থিত নয় (depth=%d colortype=%d interlace=%d)" % (depth, ctype, interlace))
    bpp = 3 if ctype == 2 else 4
    raw = zlib.decompress(b"".join(idat))
    return w, h, bpp, ctype, unfilter(raw, w, h, bpp)


def _split_masks(n):
    even = int.from_bytes(b"\x00\xff" * (n // 2 + 1), "big") & ((1 << (8 * n)) - 1)
    return even, even << 8 & ((1 << (8 * n)) - 1)


def unfilter(raw, w, h, bpp):
    """PNG-এর প্রতিটা সারির filter খুলে সারিগুলোর list (bytearray) ফেরত দেয়।"""
    stride = w * bpp
    m_lo, m_hi = _split_masks(stride)
    rows, prev = [], bytearray(stride)
    pos = 0
    for _ in range(h):
        ft = raw[pos]
        cur = bytearray(raw[pos + 1:pos + 1 + stride])
        pos += stride + 1
        if ft == 0:
            pass
        elif ft == 2:  # Up: বড় সংখ্যার যোগ দিয়ে, জোড়-বিজোড় byte আলাদা করে (carry ঠেকাতে)
            a = int.from_bytes(cur, "big")
            b = int.from_bytes(prev, "big")
            r = (((a & m_lo) + (b & m_lo)) & m_lo) | (((a & m_hi) + (b & m_hi)) & m_hi)
            cur = bytearray(r.to_bytes(stride, "big"))
        elif ft == 1:  # Sub
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 255
        elif ft == 3:  # Average
            for i in range(bpp):
                cur[i] = (cur[i] + (prev[i] >> 1)) & 255
            for i in range(bpp, stride):
                cur[i] = (cur[i] + ((cur[i - bpp] + prev[i]) >> 1)) & 255
        elif ft == 4:  # Paeth
            for i in range(bpp):
                cur[i] = (cur[i] + prev[i]) & 255
            for i in range(bpp, stride):
                a = cur[i - bpp]
                b = prev[i]
                c = prev[i - bpp]
                pa = b - c
                pb = a - c
                pc = pa + pb
                if pa < 0:
                    pa = -pa
                if pb < 0:
                    pb = -pb
                if pc < 0:
                    pc = -pc
                if pa <= pb and pa <= pc:
                    cur[i] = (cur[i] + a) & 255
                elif pb <= pc:
                    cur[i] = (cur[i] + b) & 255
                else:
                    cur[i] = (cur[i] + c) & 255
        else:
            fail("অজানা PNG filter %d" % ft)
        rows.append(cur)
        prev = cur
    return rows


def write_png(path, w, h, ctype, rows):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    out = SIG + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(out)


def parse_box(text):
    nums = [int(n) for n in re.findall(r"-?\d+", text)]
    if len(nums) != 4:
        fail("বাক্সে চারটা সংখ্যা লাগে (x1,y1,x2,y2): " + text)
    x1, y1, x2, y2 = nums
    return min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)


def draw_box(rows, w, h, bpp, box, thick, pad, color):
    x1, y1, x2, y2 = box
    x1, y1 = max(0, x1 - pad), max(0, y1 - pad)
    x2, y2 = min(w, x2 + pad), min(h, y2 + pad)
    if x2 - x1 < 2 or y2 - y1 < 2:
        fail("বাক্স ছবির বাইরে বা খুব ছোট: %s (ছবি %dx%d)" % (box, w, h))
    px = bytes(color[:3]) + (b"\xff" if bpp == 4 else b"")
    t = min(thick, (x2 - x1) // 2, (y2 - y1) // 2) or 1
    full = px * (x2 - x1)
    side = px * t
    for y in range(y1, y2):
        row = rows[y]
        if y < y1 + t or y >= y2 - t:
            row[x1 * bpp:x2 * bpp] = full
        else:
            row[x1 * bpp:(x1 + t) * bpp] = side
            row[(x2 - t) * bpp:x2 * bpp] = side
    return x1, y1, x2, y2


def main():
    ap = argparse.ArgumentParser(description="স্ক্রিনশটে লাল বাক্স আঁকে (শুধু Python 3)")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--box", action="append", required=True, help='x1,y1,x2,y2 বা "[x1,y1][x2,y2]"; একাধিকবার দেওয়া যায়')
    ap.add_argument("--thickness", type=int, default=0, help="দাগের মোটা (px); না দিলে ছবির চওড়ার ~1/150")
    ap.add_argument("--pad", type=int, default=-1, help="বাক্সের বাইরে বাড়তি জায়গা (px); না দিলে দাগের সমান")
    ap.add_argument("--color", default="255,0,0", help="R,G,B")
    a = ap.parse_args()
    if a.src == a.dst:
        fail("আসল ফাইলের উপর লেখা যাবে না; আলাদা নাম দিন (যেমন name.marked.png)")
    try:
        w, h, bpp, ctype, rows = read_png(a.src)
    except (OSError, zlib.error, struct.error) as e:
        fail("পড়া যায়নি: %s" % e)
    thick = a.thickness or max(4, round(w / 150))
    pad = thick if a.pad < 0 else a.pad
    color = [int(n) for n in a.color.split(",")]
    drawn = [draw_box(rows, w, h, bpp, parse_box(b), thick, pad, color) for b in a.box]
    write_png(a.dst, w, h, ctype, rows)
    print("OK %s (%dx%d, বাক্স %d: %s)" % (a.dst, w, h, len(drawn), "; ".join("%d,%d,%d,%d" % d for d in drawn)))


if __name__ == "__main__":
    main()
