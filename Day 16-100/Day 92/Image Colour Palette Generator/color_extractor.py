from PIL import Image
from collections import Counter


def extract_colors(img):

    if img.mode == "RGBA":
        new_img = Image.new("RGB", img.size, "white")
        new_img.paste(img, mask=img.getchannel("A"))
        img = new_img

    new_img = img.quantize(colors=10).convert("RGB")

    pixels = new_img.getdata()

    sum_pixels = len(pixels)

    count = Counter(pixels)

    most_common = count.most_common(10)

    color_data = []

    for rgb, frequency in most_common:
        hex_data = "#{:02x}{:02x}{:02x}".format(
            rgb[0], rgb[1], rgb[2]
        )

        percentage_rgb = round((frequency / sum_pixels) * 100, 2)

        color_data.append(
            (hex_data, frequency, percentage_rgb, rgb)
        )

    return color_data


