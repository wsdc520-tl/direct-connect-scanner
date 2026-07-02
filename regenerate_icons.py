#!/usr/bin/env python
"""Regenerate Android launcher icons with proper content to fix AAPT2 daemon crash."""

from PIL import Image, ImageDraw
import os

base_res = r'app\src\main\res'

icon_configs = {
    'mipmap-mdpi': 48,
    'mipmap-hdpi': 72,
    'mipmap-xhdpi': 96,
    'mipmap-xxhdpi': 144,
    'mipmap-xxxhdpi': 192,
}

for density, dp_size in icon_configs.items():
    out_dir = os.path.join(base_res, density)
    os.makedirs(out_dir, exist_ok=True)
    
    # Actual pixel size = dp * density_factor
    # mdpi=1, hdpi=1.5, xhdpi=2, xxhdpi=3, xxxhdpi=4
    factors = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
    factor = factors[density.replace('mipmap-', '')]
    pixel_size = int(dp_size * factor)
    
    # Create icon
    img = Image.new('RGBA', (pixel_size * 2, pixel_size * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    cx, cy = pixel_size, pixel_size
    r = pixel_size - 2
    
    # Blue gradient circle background
    for i in range(r, 0, -1):
        alpha = int(255 * (i / r))
        color = (30, 144, 255, min(alpha, 255))
        draw.ellipse([cx-i, cy-i, cx+i, cy+i], fill=color)
    
    # Digital human silhouette
    head_r = r // 4
    head_cx, head_cy = cx, cy - r//3
    draw.ellipse([head_cx-head_r, head_cy-head_r, head_cx+head_r, head_cy+head_r], fill='white')
    
    body_w, body_h = r//2, r
    body_x, body_y = cx - body_w//2, head_cy + head_r + 2
    draw.rounded_rectangle([body_x, body_y, body_x+body_w, body_y+body_h], radius=4, fill='white')
    
    for fname in ['ic_launcher.png', 'ic_launcher_round.png']:
        img.save(os.path.join(out_dir, fname), 'PNG')
        sz = os.path.getsize(os.path.join(out_dir, fname))
        print(f'{density}/{fname}: {sz} bytes ({pixel_size*2}x{pixel_size*2}px)')

print('\nAll icons regenerated successfully!')
