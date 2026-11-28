from io import BytesIO

from PIL import Image

from app.services import annotation_service

RED = (217, 48, 37)


def test_draws_rectangle_outline_without_filling_the_area():
    source = Image.new("RGB", (100, 100), "white")
    png = annotation_service.draw_markers(source, [(1, (100.0, 100.0, 900.0, 900.0), RED)])
    image = Image.open(BytesIO(png)).convert("RGB")

    edge = image.getpixel((8, 50))
    center = image.getpixel((50, 50))
    assert edge[0] > 150 and edge[1] < 120  # borde rojo
    assert all(channel > 240 for channel in center)  # interior intacto

    corner = image.getpixel((2, 98))
    assert all(channel > 240 for channel in corner)  # el marco es recto, no elipse
