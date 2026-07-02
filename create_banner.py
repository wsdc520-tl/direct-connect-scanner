from PIL import Image, ImageDraw

# Create 1024x500 banner for Play Store TV
img = Image.new('RGB', (1024, 500), color=(20, 30, 60))
draw = ImageDraw.Draw(img)

# Draw a simple gradient-like background
for y in range(500):
    r = int(20 + y * 0.04)
    g = int(30 + y * 0.02)
    b = int(60 + y * 0.05)
    draw.line([(0, y), (1024, y)], fill=(r, g, b))

# Add title text (white)
title = "Digital Human TV"
draw.text((312, 180), title, fill=(255, 255, 255))

# Subtitle
subtitle = "AI-Powered Virtual Assistant for Android TV"
draw.text((220, 250), subtitle, fill=(180, 200, 255))

# Save
out_path = r"D:\Docs\DigitalHumanTV\app\src\main\res\drawable\banner.png"
img.save(out_path, "PNG")
import os
print(f"Banner created: {out_path}")
print(f"Size: {img.size}")
print(f"File size: {os.path.getsize(out_path)} bytes")
