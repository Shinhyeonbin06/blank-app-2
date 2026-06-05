import streamlit as st
from PIL import Image, ImageDraw
import math
import random
import re


def parse_fraction(text: str):
    m = re.match(r"^\s*(\d+)\s*/\s*(\d+)\s*$", text)
    if not m:
        return None
    num = int(m.group(1))
    den = int(m.group(2))
    return num, den


def draw_pizza(numerator: int, denominator: int, size: int = 480, toppings=None, crust_style="기본") -> Image.Image:
    if toppings is None:
        toppings = []

    img = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2
    radius = int(size * 0.42)
    bbox = [cx - radius, cy - radius, cx + radius, cy + radius]

    cheese_color = (255, 236, 139)  # 치즈
    sauce_color = (220, 80, 60)  # 토마토 소스 (선택된 조각)
    crust_color = (160, 100, 40)

    crust_width = size // 20 if crust_style == "두꺼운 도우" else size // 35

    # Draw crust (outer ring)
    draw.ellipse([bbox[0] - crust_width, bbox[1] - crust_width, bbox[2] + crust_width, bbox[3] + crust_width], fill=crust_color)
    # Draw cheese area
    draw.ellipse(bbox, fill=cheese_color, outline=crust_color, width=max(1, size // 150))

    slice_angle = 360.0 / max(1, denominator)

    # Draw selected slices with sauce overlay
    for i in range(denominator):
        start_angle = -90 + i * slice_angle
        end_angle = start_angle + slice_angle
        if i < numerator:
            # semi-transparent sauce
            draw.pieslice(bbox, start=start_angle, end=end_angle, fill=sauce_color)

    # Divider lines
    for i in range(denominator):
        angle = math.radians(-90 + i * slice_angle)
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        draw.line((cx, cy, x, y), fill=crust_color, width=max(1, size // 180))

    # Center
    center_radius = max(4, size // 40)
    draw.ellipse([cx - center_radius, cy - center_radius, cx + center_radius, cy + center_radius], fill=crust_color)

    # Draw toppings only on selected slices
    for i in range(min(numerator, denominator)):
        # deterministic random per slice
        rng = random.Random(i + numerator * 100 + denominator * 1000)
        start_angle = -90 + i * slice_angle
        end_angle = start_angle + slice_angle
        mid_angle = math.radians((start_angle + end_angle) / 2.0)

        if "페퍼로니" in toppings:
            for _ in range(3):
                r = rng.uniform(radius * 0.25, radius * 0.75)
                theta = math.radians(rng.uniform(start_angle + 5, end_angle - 5))
                x = cx + r * math.cos(theta)
                y = cy + r * math.sin(theta)
                rad = max(6, size // 30)
                draw.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(180, 40, 40))

        if "올리브" in toppings:
            for _ in range(4):
                r = rng.uniform(radius * 0.2, radius * 0.8)
                theta = math.radians(rng.uniform(start_angle + 5, end_angle - 5))
                x = cx + r * math.cos(theta)
                y = cy + r * math.sin(theta)
                rad = max(3, size // 60)
                draw.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(30, 30, 30))

        if "버섯" in toppings:
            for _ in range(2):
                r = rng.uniform(radius * 0.25, radius * 0.7)
                theta = math.radians(rng.uniform(start_angle + 5, end_angle - 5))
                x = cx + r * math.cos(theta)
                y = cy + r * math.sin(theta)
                w = max(8, size // 40)
                h = max(5, size // 60)
                draw.ellipse([x - w, y - h, x + w, y + h], fill=(200, 180, 150))

        if "추가치즈" in toppings:
            # draw a translucent cheese overlay on the slice
            overlay_color = (255, 230, 120, 120)
            # create a temporary image for transparency
            tmp = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            tmp_draw = ImageDraw.Draw(tmp)
            tmp_draw.pieslice(bbox, start=start_angle, end=end_angle, fill=overlay_color)
            img = Image.alpha_composite(img, tmp)
            draw = ImageDraw.Draw(img)

    return img


st.title("🍕 피자 분수 시각화")
st.write("분수(예: 3/4)를 입력하면 해당 조각만 소스/토핑으로 표시합니다.")

col1, col2 = st.columns([2, 1])
with col1:
    frac_text = st.text_input("분수 입력 (예: 3/4)", value="1/4")
    examples = st.button("예시: 1/2")
    if examples:
        frac_text = "1/2"
    parsed = parse_fraction(frac_text)
    if parsed is None:
        st.error("분수를 '분자/분모' 형식으로 입력하세요. 예: 3/4")
        numerator, denominator = 0, 1
    else:
        numerator, denominator = parsed

    # clamp and validate
    if denominator < 1:
        st.error("분모는 1 이상이어야 합니다. 기본값 1로 설정합니다.")
        denominator = 1
    if numerator < 0:
        numerator = 0
    if numerator > denominator:
        st.warning("분자가 분모보다 큽니다. 분자를 분모로 맞춥니다.")
        numerator = denominator

    size = st.slider("이미지 크기", min_value=240, max_value=800, value=480, step=24)
    toppings = st.multiselect("토핑 선택", ["페퍼로니", "올리브", "버섯", "추가치즈"])
    crust_style = st.radio("도우 스타일", ["기본", "두꺼운 도우"]) 
with col2:
    st.markdown("#### 설명")
    st.write("- 입력 예: `3/4` (분자/분모)")
    st.write("- 분모는 최대 12까지 권장됩니다.")

if denominator <= 0:
    st.error("분모는 1 이상이어야 합니다.")
else:
    img = draw_pizza(int(numerator), int(denominator), int(size), toppings=toppings, crust_style=crust_style)
    st.image(img, use_column_width=False)
    st.success(f"현재 분수: {numerator}/{denominator} | 토핑: {', '.join(toppings) if toppings else '없음'}")
