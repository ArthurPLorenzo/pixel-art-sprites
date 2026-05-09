from PIL import Image

FRAME_W, FRAME_H = 32, 32
FRAMES = 4
DELAY_MS = 150   # ms por frame
SCALE = 4        # 32 → 128

sheet = Image.open(r"C:\projetos\teste\sprite sheet\mago_idle.png").convert("RGBA")

frames = []
for i in range(FRAMES):
    frame = sheet.crop((i * FRAME_W, 0, (i + 1) * FRAME_W, FRAME_H))
    frame = frame.resize((FRAME_W * SCALE, FRAME_H * SCALE), Image.NEAREST)
    converted = frame.convert("P", palette=Image.ADAPTIVE, colors=255)
    frames.append(converted)

out_path = r"C:\projetos\teste\sprite sheet\mago_idle_128.gif"
frames[0].save(
    out_path,
    save_all=True,
    append_images=frames[1:],
    duration=DELAY_MS,
    loop=0,          # loop infinito
    transparency=0,
    disposal=2,      # limpa frame anterior (evita ghost)
)
print(f"Saved: {out_path}  ({FRAME_W*SCALE}x{FRAME_H*SCALE} por frame)")
